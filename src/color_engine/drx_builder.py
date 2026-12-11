# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.4.0 - Native Pure-Python Multi-Template PowerGrade .drx Builder
Generates genuine DaVinci Resolve 21 .drx grade files (plus companion .png thumbnails) for all
4 CutFlow Node Grade Templates:
  1. Simple Grade (8 Nodes - Beginner)
  2. Standard Grade (12 Nodes - Balanced)
  3. Masking Grade (14 Nodes - Intermediate, with native Compound Masking Node)
  4. Effect PowerGrade (20 Nodes - Pro Parallel, matching the FigJam PowerGrade CutFlow spec with
     Compound Masking Node + Dual Parallel Node Mixers for Halation/Glow/FX & Vignette/Radial/Lens Blur)

Also supports full-state Primary CDL + 3D .cube LUT baking directly inside the .drx protobuf so
DaVinci Resolve Photo Albums (`Sm2MpPhotoAlbumClip`) receive complete live grades via Gallery Stills!
"""

import os
import zlib
import math
import time
import uuid
import struct
from datetime import datetime

try:
    from compression import zstd as _stdlib_zstd
    _HAS_STDLIB_ZSTD = True
except ImportError:
    _stdlib_zstd = None
    _HAS_STDLIB_ZSTD = False

from ..core.constants import (
    DEFAULT_NODE_TEMPLATE_LABEL,
    RESOLVE_LUT_ROOT,
    resolve_camera_info,
    resolve_node_template_info,
    resolve_template_info,
)

# Verified ResolveFX OpenFX Plugin IDs in DaVinci Resolve 21.0.4
CST_OFX_PLUGIN_ID = "com.blackmagicdesign.resolvefx.colorspacetransformv2"
HALATION_OFX_PLUGIN_ID = "com.blackmagicdesign.resolvefx.halationplugin"
GLOW_OFX_PLUGIN_ID = "com.blackmagicdesign.resolvefx.glow"
VIGNETTE_OFX_PLUGIN_ID = "com.blackmagicdesign.resolvefx.vignette"
RADIAL_BLUR_OFX_PLUGIN_ID = "com.blackmagicdesign.resolvefx.radialblur"
LENS_BLUR_OFX_PLUGIN_ID = "com.blackmagicdesign.resolvefx.lensblur"
GAUSSIAN_BLUR_OFX_PLUGIN_ID = "com.blackmagicdesign.resolvefx.gaussianblur"
OFX_FILTER_CONTEXT = "OfxImageEffectContextFilter"

# Native Resolve 21 Node Graph F7.8 Types
NODE_TYPE_SERIAL = 44
NODE_TYPE_PARALLEL_MIXER = 68
NODE_TYPE_COMPOUND = 126


# ==============================================================================
# 1. MINIMAL PROTOBUF, ZSTANDARD & COMPANION PNG ENCODERS (PURE STDLIB)
# ==============================================================================
def _enc_varint(val):
    v = int(val) & 0xFFFFFFFFFFFFFFFF
    out = bytearray()
    while v > 0x7F:
        out.append((v & 0x7F) | 0x80)
        v >>= 7
    out.append(v & 0x7F)
    return bytes(out)


def _pb_varint(field_num, val):
    return _enc_varint((field_num << 3) | 0) + _enc_varint(val)


def _pb_f32(field_num, val):
    return _enc_varint((field_num << 3) | 5) + struct.pack("<f", float(val))


def _pb_f64(field_num, val):
    return _enc_varint((field_num << 3) | 1) + struct.pack("<d", float(val))


def _pb_bytes(field_num, data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return _enc_varint((field_num << 3) | 2) + _enc_varint(len(data)) + data


def _zstd_compress_drx_body(raw_pb):
    """Encode protobuf into Resolve's `[0x81] + [Zstandard frame]` hex string."""
    if _HAS_STDLIB_ZSTD:
        zframe = _stdlib_zstd.compress(raw_pb)
    else:
        n = len(raw_pb)
        fhd = b"\xa0" + int(n).to_bytes(4, "little")
        bhdr = ((int(n) << 3) | 1).to_bytes(3, "little")
        zframe = b"\x28\xb5\x2f\xfd" + fhd + bhdr + raw_pb
    return (b"\x81" + zframe).hex()


def write_companion_drx_thumbnail_png(drx_path, width=96, height=54):
    """
    Write a tiny valid 96x54 dark-teal PNG alongside `drx_path` (`<stem>.png`) using pure stdlib
    so Resolve's Gallery `ImportStills()` displays a clean thumbnail and never logs an image read warning.
    """
    png_path = os.path.splitext(os.path.abspath(drx_path))[0] + ".png"
    try:
        rows = bytearray()
        for y in range(height):
            rows.append(0)  # Filter type 0 (None)
            is_accent_bar = y < 4 or y >= height - 3
            for x in range(width):
                if is_accent_bar:
                    rows.extend((0, 219, 194))  # CutFlow Teal #00dbc2
                else:
                    # Subtle darkroom gradient
                    g_add = (x * 12) // max(1, width)
                    rows.extend((22, 26 + g_add, 30 + g_add))

        def _png_chunk(tag, payload):
            crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
            return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)

        ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
        idat = zlib.compress(bytes(rows), 6)
        png_bytes = (
            b"\x89PNG\r\n\x1a\n"
            + _png_chunk(b"IHDR", ihdr)
            + _png_chunk(b"IDAT", idat)
            + _png_chunk(b"IEND", b"")
        )
        with open(png_path, "wb") as f:
            f.write(png_bytes)
        return png_path
    except Exception:
        return ""


# ==============================================================================
# 2. RESOLVE 21 NODE, PRIMARY CDL/LUT, PARALLEL MIXER, COMPOUND & OFX BUILDERS
# ==============================================================================
def _build_param_f32_entry(param_id, val):
    entry = _pb_varint(1, param_id) + _pb_bytes(2, _pb_f32(1, val))
    return _pb_bytes(3, entry)


def _build_param_varint_entry(param_id, val):
    entry = _pb_varint(1, param_id) + _pb_bytes(2, _pb_varint(2, int(val)))
    return _pb_bytes(3, entry)


def _build_param_str_entry(param_id, text_val):
    entry = _pb_varint(1, param_id) + _pb_bytes(2, _pb_bytes(5, str(text_val)))
    return _pb_bytes(3, entry)


def _build_corrector_block(corrector_type, param_entries):
    if not param_entries:
        return b""
    f2_body = _pb_varint(1, 1) + b"".join(param_entries)
    block = _pb_varint(1, corrector_type) + _pb_varint(3, 1) + _pb_bytes(6, _pb_bytes(2, f2_body))
    return _pb_bytes(1, block)


def _normalize_lut_rel_path(lut_path_or_rel):
    if not lut_path_or_rel:
        return ""
    s = str(lut_path_or_rel).strip()
    if not s:
        return ""
    if os.path.isabs(s):
        norm_root = os.path.normcase(os.path.abspath(RESOLVE_LUT_ROOT))
        norm_in = os.path.normcase(os.path.abspath(s))
        if norm_in.startswith(norm_root + os.sep):
            return os.path.relpath(s, RESOLVE_LUT_ROOT).replace("\\", "/")
    return s.replace("\\", "/")


def _build_primary_cdl_and_lut_corrector_block(
    slope_rgb=None,
    offset_rgb=None,
    sat_mult=None,
    lut_rel_path="",
):
    """
    Build Resolve 21 `corrector_type = 1` primary corrector block with verified Project.db tags:
      - `0x06000005`: Saturation multiplier (`1.0` = neutral UI 50.0)
      - `0x06000018..0x0600001A`: Offset / Lift R, G, B (`0.0` = neutral)
      - `0x0600001D..0x0600001F`: Slope / Gain R, G, B (`1.0` = neutral)
      - `0x860000A0 = 6` + `0x860000A1 = rel_path`: 3D `.cube` LUT binding
    """
    entries = []
    if sat_mult is not None and abs(float(sat_mult) - 1.0) > 1e-4:
        entries.append(_build_param_f32_entry(0x06000005, float(sat_mult)))

    if offset_rgb is not None:
        or_, og_, ob_ = [float(x) for x in offset_rgb]
        if max(abs(or_), abs(og_), abs(ob_)) > 1e-5:
            entries.append(_build_param_f32_entry(0x06000018, or_))
            entries.append(_build_param_f32_entry(0x06000019, og_))
            entries.append(_build_param_f32_entry(0x0600001A, ob_))

    if slope_rgb is not None:
        sr_, sg_, sb_ = [float(x) for x in slope_rgb]
        if max(abs(sr_ - 1.0), abs(sg_ - 1.0), abs(sb_ - 1.0)) > 1e-4:
            entries.append(_build_param_f32_entry(0x0600001D, sr_))
            entries.append(_build_param_f32_entry(0x0600001E, sg_))
            entries.append(_build_param_f32_entry(0x0600001F, sb_))

    clean_lut = _normalize_lut_rel_path(lut_rel_path)
    if clean_lut:
        entries.append(_build_param_varint_entry(0x860000A0, 6))
        entries.append(_build_param_str_entry(0x860000A1, clean_lut))

    if not entries:
        return b""
    return _build_corrector_block(1, entries)


def _build_ofx_f10_tool_list(plugin_id, params_dict, clip_version_uuid, node_id, enabled=True, ofx_version="1.4"):
    """Build F7.F10 tool list containing a native ResolveFX OpenFX plugin instance."""
    id_plugin = 0xC0000049
    id_instance = 0xC000005E
    id_enable = 0xC0000063
    id_container = 0xC0000087
    id_end = 0xC00000D2

    instance_key = f"{OFX_FILTER_CONTEXT}_{clip_version_uuid}_{node_id}"
    full_params = {"resolvefxVersion": ("str", ofx_version)}
    full_params.update(params_dict or {})

    f5_entries = []
    for pname in sorted(full_params.keys()):
        kind, pval = full_params[pname]
        if kind == "str":
            vbuf = _pb_bytes(5, str(pval))
        elif kind == "int":
            vbuf = _pb_varint(3, int(pval))
        else:
            vbuf = _pb_f64(2, float(pval))
        f5_entries.append(_pb_bytes(5, _pb_bytes(1, pname) + _pb_bytes(2, vbuf)))

    ofx_container = _pb_bytes(
        21,
        _pb_varint(1, 0x4F4659)  # "OFY"
        + _pb_bytes(2, plugin_id)
        + _pb_bytes(3, OFX_FILTER_CONTEXT)
        + _pb_varint(4, 1)
        + b"".join(f5_entries),
    )

    node_state_flag = 2 if enabled else 0
    entries = [
        _pb_bytes(1, _pb_varint(1, 0xC0000001) + _pb_bytes(2, _pb_varint(2, node_state_flag))),
        _pb_bytes(1, _pb_varint(1, id_plugin) + _pb_bytes(2, _pb_bytes(5, plugin_id))),
        _pb_bytes(1, _pb_varint(1, id_instance) + _pb_bytes(2, _pb_bytes(5, instance_key))),
        _pb_bytes(1, _pb_varint(1, id_enable) + _pb_bytes(2, _pb_varint(4, 0))),
        _pb_bytes(1, _pb_varint(1, id_container) + _pb_bytes(2, ofx_container)),
        _pb_bytes(1, _pb_varint(1, id_end) + _pb_bytes(2, _pb_varint(4, 0))),
    ]
    return _pb_bytes(10, b"".join(entries))


def _build_standard_f10_tool_list(enabled=True):
    node_state_flag = 2 if enabled else 0
    inner = _pb_varint(1, 0xC0000001) + _pb_bytes(2, _pb_varint(2, node_state_flag))
    return _pb_bytes(10, _pb_bytes(1, inner))


def _build_resolution_f3(width=1920, height=1080):
    return _pb_bytes(
        3,
        _pb_varint(1, width)
        + _pb_varint(2, height)
        + _pb_f32(3, 1.0)
        + _pb_varint(4, width)
        + _pb_varint(5, height)
        + _pb_f32(6, 1.0)
        + _pb_varint(7, width)
        + _pb_varint(8, height)
        + _pb_varint(9, 0xFFFFFFFF),
    )


def _build_serial_node_f7(node_id, node_index, x_pos, y_pos, label, enabled=True, corrector_blocks=None, f10_bytes=None, ts=0):
    parts = [
        _pb_varint(1, node_id),
        _pb_varint(2, node_index),
        _pb_varint(4, x_pos),
        _pb_varint(5, y_pos),
    ]
    if label:
        parts.append(_pb_bytes(6, label))
    parts.append(_pb_varint(7, 1))
    parts.append(_pb_varint(8, NODE_TYPE_SERIAL))

    f9_items = [b for b in (corrector_blocks or []) if b]
    f9_items.append(_pb_bytes(2, bytes([3, 4, 5, 6, 18])))
    parts.append(_pb_bytes(9, b"".join(f9_items)))
    parts.append(f10_bytes if f10_bytes is not None else _build_standard_f10_tool_list(enabled=enabled))
    parts.append(_pb_varint(12, ts))
    return _pb_bytes(7, b"".join(parts))


def _build_parallel_mixer_f7(node_id, node_index, x_pos, y_pos, label="", enabled=True, ts=0):
    """Build native Resolve 21 Parallel Mixer node (`F7.8 = 68`)."""
    parts = [
        _pb_varint(1, node_id),
        _pb_varint(2, node_index),
        _pb_varint(4, x_pos),
        _pb_varint(5, y_pos),
    ]
    if label:
        parts.append(_pb_bytes(6, label))
    parts.append(_pb_varint(7, 1))
    parts.append(_pb_varint(8, NODE_TYPE_PARALLEL_MIXER))
    parts.append(_pb_bytes(9, b""))
    parts.append(_build_standard_f10_tool_list(enabled=enabled))
    parts.append(_pb_varint(12, ts))
    return _pb_bytes(7, b"".join(parts))


def _build_compound_masking_f7(node_id, node_index, x_pos, y_pos, label="MASKING", enabled=True, ts=0):
    """
    Build native Resolve 21 Compound Node (`F7.8 = 126`) containing a clean 2-node internal
    serial masking subgraph (`SUBJECT MASK` -> `BG MASK`) in `F7.11`.
    """
    sub_first_id = 14
    sub_second_id = 15
    sub_parts = [
        _pb_varint(1, sub_second_id),
        _pb_varint(2, 1),
        _build_resolution_f3(1920, 1080),
        _build_serial_node_f7(sub_first_id, 1, 220, 220, "SUBJECT MASK", enabled=True, ts=ts),
        _build_serial_node_f7(sub_second_id, 2, 540, 220, "BG MASK", enabled=True, ts=ts),
        _pb_bytes(
            8,
            _pb_varint(1, sub_first_id)
            + _pb_varint(3, sub_second_id)
            + _pb_varint(5, 64)
            + _pb_varint(6, 64)
            + _pb_varint(7, 12),
        ),
        _pb_bytes(
            9,
            _pb_varint(1, 5)
            + _pb_varint(2, 80)
            + _pb_bytes(3, _pb_varint(1, 16) + _pb_varint(2, 64) + _pb_varint(3, 5) + _pb_varint(4, sub_first_id)),
        ),
        _pb_bytes(
            10,
            _pb_varint(1, 6)
            + _pb_varint(2, 64)
            + _pb_bytes(3, _pb_varint(1, 17) + _pb_varint(2, 64) + _pb_varint(3, 6) + _pb_varint(4, sub_second_id)),
        ),
        _pb_varint(11, 1),
        _pb_varint(12, ts),
    ]
    parts = [
        _pb_varint(1, node_id),
        _pb_varint(2, node_index),
        _pb_varint(4, x_pos),
        _pb_varint(5, y_pos),
    ]
    if label:
        parts.append(_pb_bytes(6, label))
    parts.append(_pb_varint(7, 1))
    parts.append(_pb_varint(8, NODE_TYPE_COMPOUND))
    parts.append(_pb_bytes(9, b""))
    parts.append(_build_standard_f10_tool_list(enabled=enabled))
    parts.append(_pb_bytes(11, b"".join(sub_parts)))
    parts.append(_pb_varint(12, ts))
    return _pb_bytes(7, b"".join(parts))


def _build_connection_f8(src_id, dst_id, conn_id, dst_pin_idx=0):
    msg = _pb_varint(1, src_id) + _pb_varint(3, dst_id)
    if int(dst_pin_idx) >= 1:
        msg += _pb_varint(4, int(dst_pin_idx))
    msg += _pb_varint(5, 64) + _pb_varint(6, 64) + _pb_varint(7, int(conn_id))
    return _pb_bytes(8, msg)


def _build_ptrack_ver_body_hex(width=1920, height=1080, ts=0):
    f1 = _pb_bytes(
        1,
        _pb_varint(1, 0xFFFFFFFF)
        + _pb_varint(2, 1)
        + _build_resolution_f3(width, height)
        + _pb_varint(4, 310722)
        + _pb_bytes(9, _pb_varint(1, 2) + _pb_varint(2, 64))
        + _pb_bytes(10, _pb_varint(1, 3) + _pb_varint(2, 64))
        + _pb_varint(11, 1)
        + _pb_varint(12, ts),
    )
    f3 = _pb_bytes(
        3,
        _pb_varint(4, 190)
        + _pb_varint(5, 180)
        + _pb_varint(7, 1)
        + _pb_varint(8, 85)
        + _pb_bytes(9, b"")
        + _build_standard_f10_tool_list(enabled=True)
        + _pb_varint(12, ts + 100),
    )
    return _zstd_compress_drx_body(f1 + f3)


# ==============================================================================
# 3. TOPOLOGY LAYOUTS & FULL-STATE ROLE CONFIGURATOR FOR ALL 4 TEMPLATES
# ==============================================================================
def _compute_template_positions_and_edges(node_tmpl_id, num_nodes):
    """
    Return `(coords_by_idx, edges)` where `coords_by_idx[1..N] = (x, y)` and
    `edges` is a list of `(src_idx_1based, dst_idx_1based, dst_pin_0based)`.
    Coordinates are generously spaced for easy manual node inspection & customization.
    """
    if node_tmpl_id == "simple_8":
        col_x = (190, 500, 810, 1120)
        row_y = (170, 405)
        coords = {i: (col_x[(i - 1) % 4], row_y[0 if i <= 4 else 1]) for i in range(1, 9)}
        edges = [(i, i + 1, 0) for i in range(1, 8)]
        return coords, edges

    if node_tmpl_id == "masking_14":
        col_x = (190, 480, 770, 1060, 1350)
        row_y = (155, 380, 605)
        coords = {}
        for i in range(1, 15):
            r = (i - 1) // 5
            c = (i - 1) % 5
            coords[i] = (col_x[c], row_y[r])
        edges = [(i, i + 1, 0) for i in range(1, 14)]
        return coords, edges

    if node_tmpl_id == "effect_pro_20":
        # Exact FigJam `Power Grade CutFlow` topology with Dual Parallel Node Mixers!
        coords = {
            # Row 1: Input & Primary Balance Spine
            1: (160, 150),    # DENOISE
            2: (410, 150),    # CST IN
            3: (660, 150),    # WHITE BALANCE
            4: (910, 150),    # EXPOSURE
            5: (1160, 150),   # CONTRAST
            # Row 2: Secondary Color & Compound Masking Spine
            6: (160, 380),    # SATURATION
            7: (410, 380),    # SHADOW
            8: (660, 380),    # HSL
            9: (910, 380),    # COLOR CORR
            10: (1160, 380),  # MASKING (Compound Node)
            # Parallel FX Group 1 -> Mixer 14
            11: (1450, 150),  # HALATION
            12: (1450, 380),  # GLOW
            13: (1450, 610),  # ANY EFFECT
            14: (1690, 380),  # Parallel FX Mixer 1
            # Parallel Optics Group 2 -> Mixer 18
            15: (1950, 150),  # VIGNETTE
            16: (1950, 380),  # RADIAL BLUR
            17: (1950, 610),  # LENS BLUR
            18: (2190, 380),  # Parallel Optics Mixer 2
            # Output Spine
            19: (2440, 380),  # CST OUT
            20: (2690, 380),  # LUT
        }
        edges = [
            # Serial Spine 1..10
            (1, 2, 0), (2, 3, 0), (3, 4, 0), (4, 5, 0), (5, 6, 0),
            (6, 7, 0), (7, 8, 0), (8, 9, 0), (9, 10, 0),
            # Fan-out from Compound Masking (10) to Parallel FX branches (11, 12, 13)
            (10, 11, 0), (10, 12, 0), (10, 13, 0),
            # Fan-in to Parallel FX Mixer (14) on pins 0, 1, 2
            (11, 14, 0), (12, 14, 1), (13, 14, 2),
            # Fan-out from Parallel FX Mixer (14) to Parallel Optics branches (15, 16, 17)
            (14, 15, 0), (14, 16, 0), (14, 17, 0),
            # Fan-in to Parallel Optics Mixer (18) on pins 0, 1, 2
            (15, 18, 0), (16, 18, 1), (17, 18, 2),
            # Final Output Spine 18 -> 19 (CST OUT) -> 20 (LUT)
            (18, 19, 0), (19, 20, 0),
        ]
        return coords, edges

    # Default: standard_12 (2x6 grid)
    col_x = (190, 480, 770, 1060, 1350, 1640)
    row_y = (165, 395)
    coords = {i: (col_x[(i - 1) % 6], row_y[0 if i <= 6 else 1]) for i in range(1, num_nodes + 1)}
    edges = [(i, i + 1, 0) for i in range(1, num_nodes)]
    return coords, edges


def _compute_role_cdl_and_lut(role, state, node_luts):
    """Compute optional full-state Primary CDL + 3D .cube LUT corrector block for `role`."""
    lut_map = node_luts or {}
    if not state:
        lut_only = lut_map.get(role, "")
        return _build_primary_cdl_and_lut_corrector_block(lut_rel_path=lut_only) if lut_only else b""

    if role == "wb":
        temp_n = float(state.get("temp", 0.0)) / 4000.0
        tint_n = float(state.get("tint", 0.0)) / 100.0
        r_s = max(0.05, 1.0 + temp_n * 0.45 + tint_n * 0.16)
        g_s = max(0.05, 1.0 - tint_n * 0.30)
        b_s = max(0.05, 1.0 - temp_n * 0.45 + tint_n * 0.16)
        lum_p = 0.274 * r_s + 0.673 * g_s + 0.053 * b_s
        if lum_p > 0.05:
            r_s, g_s, b_s = r_s / lum_p, g_s / lum_p, b_s / lum_p
        return _build_primary_cdl_and_lut_corrector_block(slope_rgb=(r_s, g_s, b_s))

    if role == "exposure":
        ev = float(state.get("exposure", 0.0))
        off = float(state.get("offset", 0.0))
        gain = max(0.02, math.pow(2.0, ev * 0.38))
        return _build_primary_cdl_and_lut_corrector_block(
            slope_rgb=(gain, gain, gain),
            offset_rgb=(off, off, off),
        )

    if role == "contrast":
        con = max(0.05, float(state.get("contrast", 1.000)))
        piv = max(0.08, min(0.90, float(state.get("pivot", 0.336))))
        if abs(con - 1.0) < 1e-4:
            return b""
        # Exact DaVinci Intermediate log-space contrast pivot: y = con * (x - piv) + piv
        off = piv * (1.0 - con)
        return _build_primary_cdl_and_lut_corrector_block(
            slope_rgb=(con, con, con),
            offset_rgb=(off, off, off),
        )

    if role == "saturation":
        sat_ui = max(0.0, min(100.0, float(state.get("saturation", 50.00))))
        return _build_primary_cdl_and_lut_corrector_block(sat_mult=sat_ui / 50.0)

    if role == "tone":
        tone_lut = lut_map.get("tone", "")
        if tone_lut:
            return _build_primary_cdl_and_lut_corrector_block(lut_rel_path=tone_lut)
        hi = float(state.get("highlights", 0.0)) / 100.0
        sh = float(state.get("shadows", 0.0)) / 100.0
        wh = float(state.get("whites", 0.0)) / 100.0
        bl = float(state.get("blacks", 0.0)) / 100.0
        vib = float(state.get("vibrance", 0.0)) / 100.0
        slope = max(0.25, 1.0 + wh * 0.28 + hi * 0.18)
        offset = bl * 0.055 + sh * 0.025
        sat = max(0.0, 1.0 + vib * 0.45)
        return _build_primary_cdl_and_lut_corrector_block(
            slope_rgb=(slope, slope, slope),
            offset_rgb=(offset, offset, offset),
            sat_mult=sat,
        )

    if role == "hsl":
        hsl_lut = lut_map.get("hsl", "")
        return _build_primary_cdl_and_lut_corrector_block(lut_rel_path=hsl_lut) if hsl_lut else b""

    if role == "lut":
        creative_lut = lut_map.get("lut") or state.get("lut_rel_path", "")
        return _build_primary_cdl_and_lut_corrector_block(lut_rel_path=creative_lut) if creative_lut else b""

    return b""


# ==============================================================================
# 4. PUBLIC MULTI-TEMPLATE CUTFLOW DRX GENERATOR
# ==============================================================================
def build_cutflow_12node_drx(
    out_drx_path,
    template_label=None,
    camera_label=None,
    state=None,
    node_template_label=None,
    bake_full_state=False,
    node_luts=None,
    bypass_grade=False,
    perf_60fps=False,
    write_companion_png=True,
):
    """
    Build a complete CutFlow .drx PowerGrade file for any of the 4 Node Grade Templates
    (`simple_8`, `standard_12`, `masking_14`, `effect_pro_20`), optionally baking the full
    active Primary CDL + 3D .cube LUT state directly into the .drx for Photo Album grading.
    """
    tmpl_cfg = resolve_template_info(template_label or (state.get("template_id") if state else None))
    cam_cfg = resolve_camera_info(camera_label or (state.get("camera_profile") if state else None))
    node_tmpl = resolve_node_template_info(
        node_template_label or (state.get("node_template_id") if state else DEFAULT_NODE_TEMPLATE_LABEL)
    )

    node_tmpl_id = node_tmpl["id"]
    num_nodes = int(node_tmpl["num_nodes"])
    roles_map = node_tmpl["roles"]
    idx_to_role = {idx: r_key for r_key, idx in roles_map.items()}
    labels_map = node_tmpl["labels"]
    fx_defaults = tmpl_cfg.get("fx_defaults", {})

    def _flag(key, default_val=False):
        if state and key in state:
            return bool(state.get(key))
        return bool(fx_defaults.get(key, default_val))

    nr_enabled = _flag("nr_on", False) and not perf_60fps
    hal_enabled = _flag("halation_on", False) and not perf_60fps
    glow_enabled = _flag("glow_on", False) and not perf_60fps
    vig_enabled = _flag("vignette_on", False) and not perf_60fps
    blur_enabled = _flag("blur_on", False) and not perf_60fps
    hsl_enabled = bool(state.get("hsl_on", True)) if state else True
    tone_enabled = bool(state.get("tone_on", True)) if state else True
    lut_enabled = bool(state.get("lut_on", True)) if state else True

    ts = int(time.time())
    still_uuid = str(uuid.uuid4())
    clip_ver_uuid = str(uuid.uuid4())
    track_ver_uuid = str(uuid.uuid4())

    first_node_id = 14
    last_node_id = first_node_id + num_nodes - 1

    container_parts = [
        _pb_varint(1, last_node_id),
        _pb_varint(2, 1),
        _build_resolution_f3(1920, 1080),
    ]

    coords_by_idx, edges = _compute_template_positions_and_edges(node_tmpl_id, num_nodes)

    for idx in range(1, num_nodes + 1):
        node_id = first_node_id + idx - 1
        x_pos, y_pos = coords_by_idx.get(idx, (190 + idx * 240, 220))
        role = idx_to_role.get(idx, "")
        label = labels_map.get(idx, f"NODE {idx:02d}")

        # Parallel Mixer Nodes (in 20-Node Effect PowerGrade)
        if role in ("fx_mixer_1", "fx_mixer_2"):
            mixer_on = not bypass_grade
            container_parts.append(
                _build_parallel_mixer_f7(
                    node_id=node_id,
                    node_index=idx,
                    x_pos=x_pos,
                    y_pos=y_pos,
                    label="",
                    enabled=mixer_on,
                    ts=ts,
                )
            )
            continue

        # Compound Masking Node (in 14-Node Masking Grade & 20-Node Effect PowerGrade)
        if role == "masking":
            mask_on = not bypass_grade
            container_parts.append(
                _build_compound_masking_f7(
                    node_id=node_id,
                    node_index=idx,
                    x_pos=x_pos,
                    y_pos=y_pos,
                    label=label or "MASKING",
                    enabled=mask_on,
                    ts=ts,
                )
            )
            continue

        enabled = True
        c_blocks = []
        f10_custom = None

        if role == "cst_in":
            cst_in_params = {
                "doFwdOOTF": ("int", 0),
                "doInvOOTF": ("int", int(cam_cfg.get("in_inv_ootf", 0))),
                "inputColorSpace": ("str", cam_cfg.get("in_cs", "REC709_COLORSPACE")),
                "inputGamma": ("str", cam_cfg.get("in_gamma", "REC709_GAMMA")),
                "outputColorSpace": ("str", "DWG_COLORSPACE"),
                "outputGamma": ("str", "DAV_INTER_OETF_GAMMA"),
            }
            f10_custom = _build_ofx_f10_tool_list(
                CST_OFX_PLUGIN_ID,
                cst_in_params,
                clip_ver_uuid,
                node_id,
                enabled=True,
                ofx_version="1.4",
            )
        elif role == "cst_out":
            cst_out_params = {
                "doFwdOOTF": ("int", int(tmpl_cfg.get("out_fwd_ootf", 1))),
                "doInvOOTF": ("int", 0),
                "inputColorSpace": ("str", "DWG_COLORSPACE"),
                "inputGamma": ("str", "DAV_INTER_OETF_GAMMA"),
                "outputColorSpace": ("str", tmpl_cfg.get("out_cs", "REC709_COLORSPACE")),
                "outputGamma": ("str", tmpl_cfg.get("out_gamma", "TWOPOINTFOUR_GAMMA")),
            }
            f10_custom = _build_ofx_f10_tool_list(
                CST_OFX_PLUGIN_ID,
                cst_out_params,
                clip_ver_uuid,
                node_id,
                enabled=True,
                ofx_version="1.4",
            )
        elif role == "nr":
            enabled = nr_enabled and not bypass_grade
            nr_entries = [
                _build_param_f32_entry(205520898, 8.0),   # SPATIAL_LUMA
                _build_param_f32_entry(205520899, 14.0),  # SPATIAL_CHROMA
            ]
            c_blocks.append(_build_corrector_block(15, nr_entries))
        elif role == "halation":
            enabled = hal_enabled and not bypass_grade
            f10_custom = _build_ofx_f10_tool_list(
                HALATION_OFX_PLUGIN_ID, {}, clip_ver_uuid, node_id, enabled=enabled, ofx_version="3.2"
            )
        elif role == "glow":
            enabled = glow_enabled and not bypass_grade
            f10_custom = _build_ofx_f10_tool_list(
                GLOW_OFX_PLUGIN_ID, {}, clip_ver_uuid, node_id, enabled=enabled, ofx_version="3.2"
            )
        elif role == "vignette":
            enabled = vig_enabled and not bypass_grade
            f10_custom = _build_ofx_f10_tool_list(
                VIGNETTE_OFX_PLUGIN_ID, {}, clip_ver_uuid, node_id, enabled=enabled, ofx_version="1.2"
            )
        elif role == "radial_blur":
            enabled = False  # Pre-loaded disabled in Parallel Optics Mixer for instant user creative toggle
            f10_custom = _build_ofx_f10_tool_list(
                RADIAL_BLUR_OFX_PLUGIN_ID, {}, clip_ver_uuid, node_id, enabled=enabled, ofx_version="1.1"
            )
        elif role == "blur":
            enabled = blur_enabled and not bypass_grade
            blur_plugin = LENS_BLUR_OFX_PLUGIN_ID if node_tmpl_id == "effect_pro_20" else GAUSSIAN_BLUR_OFX_PLUGIN_ID
            blur_ver = "2.0" if node_tmpl_id == "effect_pro_20" else "1.2"
            f10_custom = _build_ofx_f10_tool_list(
                blur_plugin, {}, clip_ver_uuid, node_id, enabled=enabled, ofx_version=blur_ver
            )
        elif role == "custom_fx":
            enabled = not bypass_grade
        else:
            if bypass_grade:
                enabled = False
            elif role == "hsl":
                enabled = hsl_enabled
            elif role == "tone":
                enabled = tone_enabled
            elif role == "lut":
                enabled = lut_enabled

            if bake_full_state:
                cdl_lut_block = _compute_role_cdl_and_lut(role, state, node_luts)
                if cdl_lut_block:
                    c_blocks.append(cdl_lut_block)

        container_parts.append(
            _build_serial_node_f7(
                node_id=node_id,
                node_index=idx,
                x_pos=x_pos,
                y_pos=y_pos,
                label=label,
                enabled=enabled,
                corrector_blocks=c_blocks,
                f10_bytes=f10_custom,
                ts=ts,
            )
        )

    # Graph connections (serial + parallel fan-out/fan-in)
    conn_id = 12
    for src_idx, dst_idx, pin_idx in edges:
        src_id = first_node_id + src_idx - 1
        dst_id = first_node_id + dst_idx - 1
        container_parts.append(_build_connection_f8(src_id, dst_id, conn_id, dst_pin_idx=pin_idx))
        conn_id += 1

    # Input & Output graph pins
    in_inner = _pb_varint(1, 16) + _pb_varint(2, 64) + _pb_varint(3, 5) + _pb_varint(4, first_node_id)
    container_parts.append(_pb_bytes(9, _pb_varint(1, 5) + _pb_varint(2, 80) + _pb_bytes(3, in_inner)))

    out_inner = _pb_varint(1, 17) + _pb_varint(2, 64) + _pb_varint(3, 6) + _pb_varint(4, last_node_id)
    container_parts.append(_pb_bytes(10, _pb_varint(1, 6) + _pb_varint(2, 64) + _pb_bytes(3, out_inner)))

    container_parts.append(_pb_varint(11, 1))
    container_parts.append(_pb_varint(12, ts))

    root_f1 = _pb_bytes(1, b"".join(container_parts))
    root_f3 = _pb_bytes(
        3,
        _pb_varint(4, 190)
        + _pb_varint(5, 180)
        + _pb_varint(7, 1)
        + _pb_varint(8, 84)
        + _pb_bytes(9, b"")
        + _build_standard_f10_tool_list(enabled=True)
        + _pb_varint(12, ts),
    )

    clip_body_hex = _zstd_compress_drx_body(root_f1 + root_f3)
    track_body_hex = _build_ptrack_ver_body_hex(1920, 1080, ts)
    now_iso = datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]
    grade_label = f"CutFlow {node_tmpl_id} ({tmpl_cfg['id']})"

    xml_text = f'''<?xml version="1.0" encoding="UTF-8"?>
<!--DbAppVer="21.0.4.0005" DbPrjVer="17"-->
<Gallery::GyStill DbId="{still_uuid}">
 <FieldsBlob/>
 <SrcHint>CutFlow Studio</SrcHint>
 <SrcType>1</SrcType>
 <GalleryPath/>
 <Label>{grade_label}</Label>
 <RecTC>01:00:00:00</RecTC>
 <SrcTC>00:00:00:00</SrcTC>
 <DpxDescriptor>50</DpxDescriptor>
 <Width>1920</Width>
 <Height>1080</Height>
 <BitDepth>10</BitDepth>
 <PAR>1</PAR>
 <Endianship>1</Endianship>
 <CreateTime>{now_iso}</CreateTime>
 <pClipFullVer>
  <ListMgt::LmVersion DbId="{clip_ver_uuid}">
   <FieldsBlob/>
   <Name/>
   <HasCorrection>true</HasCorrection>
   <VerType>0</VerType>
   <ImplVersion>1</ImplVersion>
   <IncludedInRecording>true</IncludedInRecording>
   <FlatPassEnabled>false</FlatPassEnabled>
   <RGBAOutputEnabled>false</RGBAOutputEnabled>
   <Body>{clip_body_hex}</Body>
   <UseVersionClipProcParams>true</UseVersionClipProcParams>
  </ListMgt::LmVersion>
 </pClipFullVer>
 <pTrackVer>
  <ListMgt::LmVersion DbId="{track_ver_uuid}">
   <FieldsBlob/>
   <Name/>
   <HasCorrection>false</HasCorrection>
   <VerType>1</VerType>
   <ImplVersion>1</ImplVersion>
   <IncludedInRecording>true</IncludedInRecording>
   <FlatPassEnabled>false</FlatPassEnabled>
   <RGBAOutputEnabled>false</RGBAOutputEnabled>
   <Body>{track_body_hex}</Body>
   <UseVersionClipProcParams>true</UseVersionClipProcParams>
  </ListMgt::LmVersion>
 </pTrackVer>
 <PrimaryCCMode>0</PrimaryCCMode>
</Gallery::GyStill>
'''
    os.makedirs(os.path.dirname(os.path.abspath(out_drx_path)), exist_ok=True)
    with open(out_drx_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(xml_text)
    if write_companion_png:
        write_companion_drx_thumbnail_png(out_drx_path)
    return out_drx_path


build_cutflow_grade_drx = build_cutflow_12node_drx
