# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.3.0 - Native Pure-Python 12-Node .drx Builder
Generates genuine DaVinci Resolve 21 .drx grade files with:
1. Visible Node Labels (`F6` on every node: CST IN, DENOISE (NR), WHITE BALANCE, EXPOSURE,
   CONTRAST, SATURATION, HALATION, GLOW, HSL COLOR, TONE, CST OUT, CREATIVE LUT)
2. Real ResolveFX `Color Space Transform` (`com.blackmagicdesign.resolvefx.colorspacetransformv2`)
   on Node 01 (Camera -> DaVinci Wide Gamut / Intermediate) and Node 11 (DWG/DI -> Rec.709 / sRGB),
   keyed with `OfxImageEffectContextFilter_<clipVersionDbId>_<nodeId>` so parameters bind natively
   in DaVinci Resolve 21.0+!
3. Real Studio Motion Effects Spatial NR on Node 02, ResolveFX Halation on Node 07, and ResolveFX
   Glow on Node 08, arranged in a clean 2x6 grid layout — ZERO manual Alt+S setup required!
"""

import os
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
    NODE_CST_IN,
    NODE_NR,
    NODE_HALATION,
    NODE_GLOW,
    NODE_CST_OUT,
    NODE_LABELS,
    TOTAL_PIPELINE_NODES,
    resolve_camera_info,
    resolve_template_info,
)

CST_OFX_PLUGIN_ID = "com.blackmagicdesign.resolvefx.colorspacetransformv2"
HALATION_OFX_PLUGIN_ID = "com.blackmagicdesign.resolvefx.halationplugin"
GLOW_OFX_PLUGIN_ID = "com.blackmagicdesign.resolvefx.glow"
OFX_FILTER_CONTEXT = "OfxImageEffectContextFilter"


# ==============================================================================
# 1. MINIMAL PROTOBUF + RFC 8878 ZSTANDARD ENCODERS (100% PURE PYTHON STDLIB)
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
    """
    Encode protobuf into Resolve's `[0x81] + [Zstandard frame]` hex string.
    Uses Python 3.14+ stdlib C zstd when available, or emits a 100% valid RFC 8878
    Single-Segment Raw_Block Zstd frame (verified against official libzstd) on older Pythons.
    """
    if _HAS_STDLIB_ZSTD:
        zframe = _stdlib_zstd.compress(raw_pb)
    else:
        n = len(raw_pb)
        # RFC 8878: Magic (4B) + FHD 0xA0 (FCS_Field_Size=4B, Single_Segment=1) + FCS (4B LE)
        # + Block_Header (3B LE: Last_Block=1, Block_Type=0 Raw_Block, Block_Size=n)
        fhd = b"\xa0" + int(n).to_bytes(4, "little")
        bhdr = ((int(n) << 3) | 1).to_bytes(3, "little")
        zframe = b"\x28\xb5\x2f\xfd" + fhd + bhdr + raw_pb
    return (b"\x81" + zframe).hex()


# ==============================================================================
# 2. RESOLVE 21 NODE, CORRECTOR & OPENFX CONTAINER BUILDERS
# ==============================================================================
def _build_param_f32_entry(param_id, val):
    entry = _pb_varint(1, param_id) + _pb_bytes(2, _pb_f32(1, val))
    return _pb_bytes(3, entry)


def _build_corrector_block(corrector_type, param_entries):
    if not param_entries:
        return b""
    f2_body = _pb_varint(1, 1) + b"".join(param_entries)
    block = _pb_varint(1, corrector_type) + _pb_varint(3, 1) + _pb_bytes(6, _pb_bytes(2, f2_body))
    return _pb_bytes(1, block)


def _build_ofx_f10_tool_list(plugin_id, params_dict, clip_version_uuid, node_id, enabled=True, ofx_version="1.4"):
    """
    Build F7.F10 tool list containing a real ResolveFX OpenFX plugin with Resolve 21's
    required keyed instance string (`OfxImageEffectContextFilter_<clipVersionDbId>_<nodeId>`).
    """
    id_plugin = 0xC0000049
    id_instance = 0xC000005E
    id_enable = 0xC0000063
    id_container = 0xC0000087
    id_end = 0xC00000D2

    instance_key = f"{OFX_FILTER_CONTEXT}_{clip_version_uuid}_{node_id}"
    full_params = {"resolvefxVersion": ("str", ofx_version)}
    full_params.update(params_dict)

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


def _build_node_f7(node_id, node_index, x_pos, y_pos, label, enabled=True, corrector_blocks=None, f10_bytes=None, ts=0):
    parts = [
        _pb_varint(1, node_id),
        _pb_varint(2, node_index),
        _pb_varint(4, x_pos),
        _pb_varint(5, y_pos),
    ]
    if label:
        parts.append(_pb_bytes(6, label))
    parts.append(_pb_varint(7, 1))
    parts.append(_pb_varint(8, 44))

    f9_items = list(corrector_blocks or [])
    # Standard compact sub-corrector presence marker list [3, 4, 5, 6, 18] observed in Resolve 21.0.4
    f9_items.append(_pb_bytes(2, bytes([3, 4, 5, 6, 18])))
    parts.append(_pb_bytes(9, b"".join(f9_items)))

    parts.append(f10_bytes if f10_bytes is not None else _build_standard_f10_tool_list(enabled=enabled))
    parts.append(_pb_varint(12, ts))
    return _pb_bytes(7, b"".join(parts))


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
# 3. PUBLIC 12-NODE CUTFLOW DRX GENERATOR
# ==============================================================================
def build_cutflow_12node_drx(out_drx_path, template_label=None, camera_label=None, state=None):
    """
    Build a complete 12-Node CutFlow .drx file with:
    - Exact Node Labels on all 12 nodes
    - Clean 2-row x 6-column Node Graph layout
    - Native ResolveFX Color Space Transform on Node 01 (CST IN) and Node 11 (CST OUT)
    - Native Motion Effects Spatial NR on Node 02, ResolveFX Halation on Node 07, ResolveFX Glow on Node 08
    """
    tmpl_cfg = resolve_template_info(template_label)
    cam_cfg = resolve_camera_info(camera_label)
    fx_defaults = tmpl_cfg.get("fx_defaults", {})

    nr_enabled = bool(state.get("nr_on", fx_defaults.get("nr_on", False))) if state else bool(fx_defaults.get("nr_on", False))
    hal_enabled = bool(state.get("halation_on", fx_defaults.get("halation_on", False))) if state else bool(fx_defaults.get("halation_on", False))
    glow_enabled = bool(state.get("glow_on", fx_defaults.get("glow_on", False))) if state else bool(fx_defaults.get("glow_on", False))

    ts = int(time.time())
    still_uuid = str(uuid.uuid4())
    clip_ver_uuid = str(uuid.uuid4())
    track_ver_uuid = str(uuid.uuid4())

    # Match Resolve 21.0.4 native 12-node ID scheme (14..25)
    first_node_id = 14
    last_node_id = first_node_id + TOTAL_PIPELINE_NODES - 1  # 25

    container_parts = [
        _pb_varint(1, last_node_id),
        _pb_varint(2, 1),
        _build_resolution_f3(1920, 1080),
    ]

    # Neat 2-row x 6-column grid in Resolve's Node Graph editor
    col_x = (190, 480, 770, 1060, 1350, 1640)
    row_y = (165, 395)

    for idx in range(1, TOTAL_PIPELINE_NODES + 1):
        node_id = first_node_id + idx - 1
        col_i = (idx - 1) % 6
        row_i = 0 if idx <= 6 else 1
        x_pos = col_x[col_i]
        y_pos = row_y[row_i]
        label = NODE_LABELS.get(idx, f"NODE {idx:02d}")

        enabled = True
        c_blocks = []
        f10_custom = None

        if idx == NODE_CST_IN:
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
        elif idx == NODE_NR:
            enabled = nr_enabled
            # Pre-configure gentle Studio Spatial Luma (8.0) & Chroma (14.0) NR in Motion Effects (ct15)
            nr_entries = [
                _build_param_f32_entry(205520898, 8.0),   # SPATIAL_LUMA
                _build_param_f32_entry(205520899, 14.0),  # SPATIAL_CHROMA
            ]
            c_blocks.append(_build_corrector_block(15, nr_entries))
        elif idx == NODE_HALATION:
            enabled = hal_enabled
            f10_custom = _build_ofx_f10_tool_list(
                HALATION_OFX_PLUGIN_ID,
                {},
                clip_ver_uuid,
                node_id,
                enabled=enabled,
                ofx_version="3.2",
            )
        elif idx == NODE_GLOW:
            enabled = glow_enabled
            f10_custom = _build_ofx_f10_tool_list(
                GLOW_OFX_PLUGIN_ID,
                {},
                clip_ver_uuid,
                node_id,
                enabled=enabled,
                ofx_version="3.2",
            )
        elif idx == NODE_CST_OUT:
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

        container_parts.append(
            _build_node_f7(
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

    # Serial connections 14->15 .. 24->25 (conn_idx 12..22, matching native Resolve 21.0.4 export)
    for i in range(TOTAL_PIPELINE_NODES - 1):
        src_id = first_node_id + i
        dst_id = first_node_id + i + 1
        conn_msg = (
            _pb_varint(1, src_id)
            + _pb_varint(3, dst_id)
            + _pb_varint(5, 64)
            + _pb_varint(6, 64)
            + _pb_varint(7, 12 + i)
        )
        container_parts.append(_pb_bytes(8, conn_msg))

    # Input & Output graph pins matching native Resolve 21.0.4 12-node capture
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
    grade_label = f"CutFlow {tmpl_cfg['id']}"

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
    return out_drx_path
