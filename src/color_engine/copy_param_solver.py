# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.4.0 - DWG Pipeline-Aware Reference Color Solver & Filmic Residual LUT Baker

Upgrades in v1.4.0:
1. Exact sRGB-in / sRGB-out symmetry for Photo Album Copy Preset (`out_srgb=True`), eliminating
   2.4 vs sRGB toe gamma drift on still photos.
2. Standardized `CutFlow_xxxxxx.cube` naming and `TITLE` header on generated residual LUTs, plus
   Oklab perceptual matching across all 36 categories / 244 built-in CutFlow LUTs.
3. Clear English `recipe_summary` readout so users immediately see which sliders (WB, Exposure,
   Contrast, Tone, HSL, LUT) were populated and can tweak them live.
"""

import os
import math

try:
    import numpy as np
    from PIL import Image
    HAS_IMAGE_DEPS = True
except ImportError:
    HAS_IMAGE_DEPS = False

from ..core.constants import HSL_CHANNELS, format_cutflow_lut_filename


# ==============================================================================
# 1. COLOR SPACE PRIMITIVES: sRGB / Rec.709 <-> Linear <-> DWG/DI <-> CIE Oklab
# ==============================================================================
_MAT_REC709_TO_DWG_NP = (
    (0.560849, 0.273533, 0.165618),
    (0.069969, 0.859068, 0.070963),
    (0.017546, 0.077250, 0.905204),
)

_MAT_DWG_TO_REC709_NP = (
    (1.862962, -0.566523, -0.296439),
    (-0.149807, 1.217872, -0.068065),
    (-0.023326, -0.092952, 1.116278),
)

_HSL_LOBES = (
    ("red",     10.0,  42.0),
    ("orange",  42.0,  36.0),
    ("yellow",  78.0,  40.0),
    ("green",   130.0, 52.0),
    ("aqua",    185.0, 45.0),
    ("blue",    235.0, 48.0),
    ("purple",  282.0, 42.0),
    ("magenta", 326.0, 44.0),
)


def _srgb_to_linear(srgb):
    srgb = np.clip(srgb, 0.0, 1.0)
    return np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)


def _linear_to_srgb(lin):
    lin = np.clip(lin, 0.0, 1.0)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * (np.maximum(lin, 0.0) ** (1.0 / 2.4)) - 0.055)


def _rec709_to_linear(rec):
    rec = np.clip(rec, 0.0, 1.0)
    return rec ** 2.4


def _linear_to_rec709(lin):
    lin = np.clip(lin, 0.0, 1.0)
    return np.maximum(lin, 0.0) ** (1.0 / 2.4)


def _lin_to_di(lin):
    """Vectorized Blackmagic DaVinci Intermediate OETF (18% gray -> 0.336043)."""
    lin = np.maximum(lin, 0.0)
    return np.where(lin <= 0.00262409, lin * 10.44426855, (np.log2(lin + 0.0075) + 7.0) * 0.07329248)


def _di_to_lin(val):
    """Vectorized Blackmagic DaVinci Intermediate EOTF."""
    val = np.maximum(val, 0.0)
    return np.where(val <= 0.02740668, val / 10.44426855, (2.0 ** ((val / 0.07329248) - 7.0)) - 0.0075)


def _soft_highlight_rolloff_np(x):
    """Exact vectorized match of system_luts._soft_highlight_rolloff (knee = 0.90)."""
    x = np.maximum(x, 0.0)
    knee = 0.90
    span = 1.0 - knee
    compressed = knee + span * (1.0 - np.exp(-np.maximum(x - knee, 0.0) / span))
    return np.where(x <= knee, x, compressed)


def _soft_gamut_compress_linear(lin_rgb):
    """
    Smoothly compress out-of-gamut negative or >1.0 linear RGB excursions toward luminance
    so saturated colors never suffer single-channel hard clipping or hue skew.
    """
    y = (0.2126 * lin_rgb[..., 0] + 0.7152 * lin_rgb[..., 1] + 0.0722 * lin_rgb[..., 2])[..., np.newaxis]
    y_safe = np.clip(y, 1e-4, 0.9999)
    diff = lin_rgb - y_safe

    # Softly damp negative excursions below 0
    min_ch = np.min(lin_rgb, axis=-1, keepdims=True)
    neg_scale = np.where(min_ch < 0.0, y_safe / np.maximum(y_safe - min_ch, 1e-4), 1.0)
    neg_scale = 1.0 - (1.0 - neg_scale) * 0.92
    rgb1 = y_safe + diff * neg_scale

    # Softly roll off excursions above 1.0 while preserving hue angle
    max_ch = np.max(rgb1, axis=-1, keepdims=True)
    over = np.maximum(max_ch - 0.88, 0.0)
    hi_target = np.where(max_ch > 0.88, 0.88 + 0.12 * (1.0 - np.exp(-over / 0.16)), max_ch)
    hi_scale = np.where(max_ch > 0.88, np.maximum(hi_target - y_safe, 0.0) / np.maximum(max_ch - y_safe, 1e-4), 1.0)
    rgb2 = y_safe + (rgb1 - y_safe) * np.clip(hi_scale, 0.0, 1.0)
    return np.clip(rgb2, 0.0, 1.0)


def _srgb_to_oklab(srgb):
    """Convert sRGB (..., 3) in [0..1] to perceptual CIE Oklab (L, a, b)."""
    lin = _srgb_to_linear(srgb)
    r, g, b = lin[..., 0], lin[..., 1], lin[..., 2]

    l_lms = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m_lms = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s_lms = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b

    l_ = np.cbrt(np.maximum(l_lms, 0.0))
    m_ = np.cbrt(np.maximum(m_lms, 0.0))
    s_ = np.cbrt(np.maximum(s_lms, 0.0))

    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_out = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return np.stack([L, a, b_out], axis=-1)


def _oklab_to_srgb(lab):
    """Convert CIE Oklab (..., 3) back to sRGB [0..1] with soft gamut compression."""
    L, a, b = np.clip(lab[..., 0], 0.0, 1.0), lab[..., 1], lab[..., 2]

    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b

    l_lms = l_ * l_ * l_
    m_lms = m_ * m_ * m_
    s_lms = s_ * s_ * s_

    r = +4.0767416621 * l_lms - 3.3077115913 * m_lms + 0.2309699292 * s_lms
    g = -1.2684380046 * l_lms + 2.6097574011 * m_lms - 0.3413193965 * s_lms
    bl = -0.0041960863 * l_lms - 0.7034186147 * m_lms + 1.7076147010 * s_lms

    lin = _soft_gamut_compress_linear(np.stack([r, g, bl], axis=-1))
    return _linear_to_srgb(lin)


def _smoothstep_np(edge0, edge1, x):
    t = np.clip((x - edge0) / max(1e-6, edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _load_rgb_2d(image_path, max_dim=256):
    img = Image.open(image_path).convert("RGB")
    resampling = getattr(Image, "Resampling", Image).BILINEAR
    img.thumbnail((max_dim, max_dim), resampling)
    return np.asarray(img, dtype=np.float32) / 255.0


def _skin_mask_oklab(lab):
    """Smooth perceptual mask [0..1] around human skin hue (~35-58 deg in Oklab a,b) & mid-L."""
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    chroma = np.sqrt(a * a + b * b)
    hue_deg = (np.degrees(np.arctan2(b, a)) + 360.0) % 360.0

    hue_diff = np.abs(hue_deg - 48.0)
    hue_diff = np.minimum(hue_diff, 360.0 - hue_diff)
    w_hue = _smoothstep_np(30.0, 8.0, hue_diff)
    w_chr = _smoothstep_np(0.012, 0.038, chroma) * _smoothstep_np(0.18, 0.11, chroma)
    w_lum = _smoothstep_np(0.22, 0.40, L) * _smoothstep_np(0.90, 0.72, L)
    return (w_hue * w_chr * w_lum)[..., np.newaxis]


# ==============================================================================
# 2. EXACT VECTORIZED RESOLVE DWG PIPELINE SIMULATOR (NODES 01 .. 11)
# ==============================================================================
def _apply_cdl_np(rgb, slope, offset, power, sat=1.0):
    v = np.maximum(0.0, rgb * slope + offset)
    v = np.where(v > 0.0, v ** power, 0.0)
    if abs(sat - 1.0) > 1e-5:
        lum = (0.2126 * v[..., 0] + 0.7152 * v[..., 1] + 0.0722 * v[..., 2])[..., np.newaxis]
        v = lum + (v - lum) * sat
    return np.clip(v, 0.0, 1.0)


def _apply_node09_hsl_di_np(di_rgb, hsl_dict, skin_prot=50.0):
    """Exact vectorized NumPy match of system_luts.bake_node09_hsl_lut in DWG/DI space."""
    if not hsl_dict:
        return di_rgb
    has_active = any(
        abs(float(v.get("h", 0.0))) > 0.5 or abs(float(v.get("s", 0.0))) > 0.5 or abs(float(v.get("l", 0.0))) > 0.5
        for v in hsl_dict.values()
    )
    if not has_active:
        return di_rgb

    r, g, b = di_rgb[..., 0], di_rgb[..., 1], di_rgb[..., 2]
    luma = 0.274118 * r + 0.673192 * g + 0.052690 * b
    ca = r - luma
    cb = 0.5 * (r + g) - b
    chroma = np.sqrt(ca * ca + cb * cb)
    hue_deg = (np.degrees(np.arctan2(cb, ca)) + 360.0) % 360.0

    dh = np.zeros_like(luma)
    ds = np.zeros_like(luma)
    dl = np.zeros_like(luma)

    for key, c_deg, w_deg in _HSL_LOBES:
        entry = hsl_dict.get(key) or {}
        vh = float(entry.get("h", 0.0)) / 100.0
        vs = float(entry.get("s", 0.0)) / 100.0
        vl = float(entry.get("l", 0.0)) / 100.0
        if abs(vh) < 1e-4 and abs(vs) < 1e-4 and abs(vl) < 1e-4:
            continue
        diff = np.abs(hue_deg - c_deg)
        diff = np.minimum(diff, 360.0 - diff)
        t = np.clip(1.0 - diff / w_deg, 0.0, 1.0)
        w = t * t * (3.0 - 2.0 * t)
        dh += w * vh * 0.52
        ds += w * vs
        dl += w * vl

    skin_diff = np.abs(hue_deg - 34.0)
    skin_diff = np.minimum(skin_diff, 360.0 - skin_diff)
    t_sk = np.clip(1.0 - skin_diff / 26.0, 0.0, 1.0)
    skin_w = (t_sk * t_sk * (3.0 - 2.0 * t_sk)) * (1.0 - np.clip(np.abs(luma - 0.36) * 3.0, 0.0, 1.0))
    shield = 1.0 - (float(skin_prot) / 100.0) * 0.75 * skin_w

    dh *= shield
    ds *= shield
    dl *= shield

    cos_h = np.cos(dh)
    sin_h = np.sin(dh)
    dr, dg, db = r - luma, g - luma, b - luma
    sm = np.maximum(0.0, 1.0 + ds * 0.85)

    rr = (dr * cos_h - (dg - db) * 0.57735 * sin_h) * sm
    rg = (dg * cos_h - (db - dr) * 0.57735 * sin_h) * sm
    rb = (db * cos_h - (dr - dg) * 0.57735 * sin_h) * sm

    cn = np.clip(chroma * 3.5, 0.0, 1.0)
    nl = luma + dl * 0.14 * cn
    out = np.stack([nl + rr, nl + rg, nl + rb], axis=-1)
    return np.where((chroma < 1e-5)[..., np.newaxis], di_rgb, np.clip(out, 0.0, 1.0))


def simulate_dwg_pipeline_np(src_rgb, params, include_hsl=True, include_tone=True, out_srgb=False):
    """
    Exact forward simulation of CutFlow's Resolve 12-Node DWG pipeline (Nodes 01 through 11).
    Ensures zero mismatch and zero double-application when computing secondary nodes & Node 12 LUT!
    """
    mat_in = np.asarray(_MAT_REC709_TO_DWG_NP, dtype=np.float32)
    mat_out = np.asarray(_MAT_DWG_TO_REC709_NP, dtype=np.float32)

    # Node 01: CST_IN (Rec.709 or sRGB -> Linear -> DWG -> DaVinci Intermediate)
    lin_in = _srgb_to_linear(src_rgb) if out_srgb else _rec709_to_linear(src_rgb)
    dwg_lin = np.maximum(0.0, lin_in @ mat_in.T)
    di = _lin_to_di(dwg_lin)

    # Node 03: White Balance CDL
    temp_n = float(params.get("temp", 0.0)) / 4000.0
    tint_n = float(params.get("tint", 0.0)) / 100.0
    r_s = max(0.05, 1.0 + temp_n * 0.45 + tint_n * 0.16)
    g_s = max(0.05, 1.0 - tint_n * 0.30)
    b_s = max(0.05, 1.0 - temp_n * 0.45 + tint_n * 0.16)
    lum_p = 0.274 * r_s + 0.673 * g_s + 0.053 * b_s
    if lum_p > 0.05:
        r_s, g_s, b_s = r_s / lum_p, g_s / lum_p, b_s / lum_p
    di = _apply_cdl_np(di, np.array([r_s, g_s, b_s], dtype=np.float32), 0.0, 1.0, 1.0)

    # Node 04: Exposure & Offset CDL
    ev = float(params.get("exposure", 0.0))
    off = float(params.get("offset", 0.0))
    gain = max(0.02, math.pow(2.0, ev * 0.38))
    di = _apply_cdl_np(di, gain, off, 1.0, 1.0)

    # Node 05: Contrast & Pivot CDL
    con = max(0.05, float(params.get("contrast", 1.000)))
    piv = max(0.08, min(0.90, float(params.get("pivot", 0.336))))
    if abs(con - 1.0) < 1e-4:
        c_slope, c_off, c_pwr = 1.0, 0.0, 1.0
    else:
        c_pwr = max(0.25, min(3.0, 1.0 / max(0.30, con))) if con >= 1.0 else (1.0 + (1.0 - con) * 0.85)
        t_pre = math.pow(piv, 1.0 / c_pwr)
        c_slope = max(0.10, 0.5 * (con + t_pre / piv))
        c_off = t_pre - piv * c_slope
    di = _apply_cdl_np(di, c_slope, c_off, c_pwr, 1.0)

    # Node 06: Saturation CDL
    sat_ui = max(0.0, min(100.0, float(params.get("saturation", 50.00))))
    di = _apply_cdl_np(di, 1.0, 0.0, 1.0, sat_ui / 50.0)

    # Node 09: 8-Channel HSL
    if include_hsl and params.get("hsl"):
        di = _apply_node09_hsl_di_np(di, params["hsl"], params.get("skin_prot", 50.0))

    # Node 10: Tone Recovery & Vibrance Live CDL
    if include_tone:
        hi = float(params.get("highlights", 0.0)) / 100.0
        sh = float(params.get("shadows", 0.0)) / 100.0
        wh = float(params.get("whites", 0.0)) / 100.0
        bl = float(params.get("blacks", 0.0)) / 100.0
        vib = float(params.get("vibrance", 0.0)) / 100.0
        t_slope = max(0.25, 1.0 + wh * 0.28 + hi * 0.18)
        t_off = bl * 0.055 + sh * 0.020
        t_pwr = max(0.35, min(2.40, 1.0 - sh * 0.32 + hi * 0.10))
        t_sat = max(0.0, 1.0 + vib * 0.45)
        di = _apply_cdl_np(di, t_slope, t_off, t_pwr, t_sat)

    # Node 11: CST_OUT (DI -> Linear DWG -> Rec.709 / sRGB with soft shoulder)
    lin_out = _di_to_lin(di) @ mat_out.T
    lin_rolled = _soft_highlight_rolloff_np(np.maximum(0.0, lin_out))
    if out_srgb:
        return _linear_to_srgb(lin_rolled)
    return _linear_to_rec709(lin_rolled)


# ==============================================================================
# 3. ILLUMINANT-AWARE & COMPOSITION-INVARIANT PARAMETER ESTIMATORS
# ==============================================================================
def _estimate_illuminant_ab(lab_flat):
    """
    Estimate global color cast / illuminant vector (a, b) by weighting near-neutral (low-chroma)
    midtone & upper-midtone pixels higher than saturated objects, preventing grass/sky/clothes
    from masquerading as a White Balance shift.
    """
    L = lab_flat[:, 0]
    ab = lab_flat[:, 1:3]
    chroma = np.sqrt(ab[:, 0] ** 2 + ab[:, 1] ** 2)

    valid = (L > 0.22) & (L < 0.90)
    if np.sum(valid) < 40:
        return np.median(ab, axis=0)

    ab_v = ab[valid]
    c_v = chroma[valid]
    L_v = L[valid]

    # Near-neutral Gaussian weight + upper-midtone preference (grey/white surfaces reflect illuminant best)
    w_achrom = np.exp(-((c_v / 0.052) ** 2))
    w_lum = 0.65 + 0.35 * _smoothstep_np(0.35, 0.80, L_v)
    weights = w_achrom * w_lum + 0.06  # small floor so colorful stylized grades still register gently

    achrom_mean = np.average(ab_v, axis=0, weights=weights)
    global_med = np.median(ab_v, axis=0)
    # 72% illuminant-neutral anchor + 28% overall grade cast
    return 0.72 * achrom_mean + 0.28 * global_med


def _soft_cap(val, limit):
    """Smooth hyperbolic tangent soft limiter so extreme references never slam hard clamps."""
    if limit <= 1e-6:
        return 0.0
    return float(limit * math.tanh(float(val) / float(limit)))


def _detect_post_fx_heuristics(src_2d, ref_2d):
    ref_luma = 0.2126 * ref_2d[..., 0] + 0.7152 * ref_2d[..., 1] + 0.0722 * ref_2d[..., 2]
    src_luma = 0.2126 * src_2d[..., 0] + 0.7152 * src_2d[..., 1] + 0.0722 * src_2d[..., 2]

    def _shadow_hf_noise(lum):
        if lum.shape[0] < 6 or lum.shape[1] < 6:
            return 0.0
        lap = (
            4.0 * lum[1:-1, 1:-1]
            - lum[:-2, 1:-1]
            - lum[2:, 1:-1]
            - lum[1:-1, :-2]
            - lum[1:-1, 2:]
        )
        dark_mask = lum[1:-1, 1:-1] < 0.28
        if np.sum(dark_mask) < 30:
            return 0.0
        return float(np.std(lap[dark_mask]))

    src_noise = _shadow_hf_noise(src_luma)
    ref_noise = _shadow_hf_noise(ref_luma)
    nr_recommended = bool(src_noise > 0.034 and ref_noise < src_noise * 0.72)

    p95 = float(np.percentile(ref_luma, 95))
    hi_mask = ref_luma >= max(0.75, p95)
    halation_recommended = False
    glow_recommended = False

    if np.sum(hi_mask) > 15 and ref_2d.shape[0] >= 8 and ref_2d.shape[1] >= 8:
        dil = hi_mask.copy()
        for shift in (-2, -1, 1, 2):
            dil |= np.roll(hi_mask, shift, axis=0)
            dil |= np.roll(hi_mask, shift, axis=1)
        ring = dil & (~hi_mask)
        if np.sum(ring) > 20:
            rg_ring = float(np.mean(ref_2d[..., 0][ring] - ref_2d[..., 1][ring]))
            rg_global = float(np.mean(ref_2d[..., 0] - ref_2d[..., 1]))
            halation_recommended = (rg_ring - rg_global) > 0.052

            ring_luma = float(np.mean(ref_luma[ring]))
            mid_luma = float(np.median(ref_luma))
            glow_recommended = (ring_luma - mid_luma) > 0.26

    return {
        "nr_on": nr_recommended,
        "halation_on": halation_recommended,
        "glow_on": glow_recommended,
    }


def _extract_8ch_hsl(src_after_prim_rgb, ref_rgb, strength=0.85, protect_skin=True):
    """
    Extract clean, bounded 8-Channel Hue, Saturation, and Luminance adjustments for Node 09
    in DWG/DI hue coordinates so selective color styling (teal skies, muted greens, warm golds)
    is editable directly in Tab 3 instead of hidden inside an unstable 3D matrix!
    """
    mat_in = np.asarray(_MAT_REC709_TO_DWG_NP, dtype=np.float32)
    s_di = _lin_to_di(np.maximum(0.0, _rec709_to_linear(src_after_prim_rgb) @ mat_in.T)).reshape(-1, 3)
    r_di = _lin_to_di(np.maximum(0.0, _rec709_to_linear(ref_rgb) @ mat_in.T)).reshape(-1, 3)

    def _di_polar(di):
        lum = 0.274118 * di[:, 0] + 0.673192 * di[:, 1] + 0.052690 * di[:, 2]
        ca = di[:, 0] - lum
        cb = 0.5 * (di[:, 0] + di[:, 1]) - di[:, 2]
        chr_ = np.sqrt(ca * ca + cb * cb)
        hue_ = (np.degrees(np.arctan2(cb, ca)) + 360.0) % 360.0
        return lum, chr_, hue_

    s_lum, s_chr, s_hue = _di_polar(s_di)
    r_lum, r_chr, r_hue = _di_polar(r_di)

    hsl_out = {}
    for key, c_deg, w_deg in _HSL_LOBES:
        half_w = w_deg * 0.62
        s_diff = np.minimum(np.abs(s_hue - c_deg), 360.0 - np.abs(s_hue - c_deg))
        r_diff = np.minimum(np.abs(r_hue - c_deg), 360.0 - np.abs(r_hue - c_deg))

        s_mask = (s_diff < half_w) & (s_chr > 0.024) & (s_lum > 0.08) & (s_lum < 0.85)
        r_mask = (r_diff < half_w) & (r_chr > 0.020) & (r_lum > 0.08) & (r_lum < 0.85)

        n_s = int(np.sum(s_mask))
        n_r = int(np.sum(r_mask))

        h_val, s_val, l_val = 0.0, 0.0, 0.0
        if n_s >= 35 and n_r >= 35:
            # Circular hue difference in degrees -> Node 09 [-100..+100] (~30 deg full scale)
            s_ang = np.radians(s_hue[s_mask])
            r_ang = np.radians(r_hue[r_mask])
            s_mean_deg = math.degrees(math.atan2(float(np.mean(np.sin(s_ang))), float(np.mean(np.cos(s_ang))))) % 360.0
            r_mean_deg = math.degrees(math.atan2(float(np.mean(np.sin(r_ang))), float(np.mean(np.cos(r_ang))))) % 360.0
            d_deg = ((r_mean_deg - s_mean_deg + 180.0) % 360.0) - 180.0
            h_val = _soft_cap(d_deg * 2.1 * strength, 36.0)

            # Chroma ratio -> Sat [-100..+100]
            sc_med = max(0.018, float(np.median(s_chr[s_mask])))
            rc_med = max(0.010, float(np.median(r_chr[r_mask])))
            s_val = _soft_cap(((rc_med / sc_med) - 1.0) * 68.0 * strength, 45.0)

            # Luma delta -> Lum [-100..+100]
            dl_med = float(np.median(r_lum[r_mask]) - np.median(s_lum[s_mask]))
            l_val = _soft_cap(dl_med * 145.0 * strength, 32.0)
        elif n_s >= 45 and n_r < 12 and key not in ("red", "orange"):
            # Reference strongly suppresses this hue family (e.g., desaturated greens in moody/teal-orange looks!)
            s_val = _soft_cap(-28.0 * strength, 32.0)

        if protect_skin and key in ("orange", "red"):
            lim_h = 10.0 if key == "orange" else 16.0
            lim_s = 14.0 if key == "orange" else 22.0
            h_val = float(np.clip(h_val, -lim_h, lim_h))
            s_val = float(np.clip(s_val, -lim_s, lim_s))
            l_val = float(np.clip(l_val, -12.0, 14.0))

        hsl_out[key] = {
            "h": float(round(h_val)),
            "s": float(round(s_val)),
            "l": float(round(l_val)),
        }

    return hsl_out


# ==============================================================================
# 4. MONOTONIC PCHIP & SMOOTH FILMIC 3D RESIDUAL LUT BAKER (NODE 12)
# ==============================================================================
def _pchip_eval(x_knots, y_knots, x_eval):
    """
    Monotonic Piecewise Cubic Hermite Interpolating Polynomial (Fritsch-Carlson).
    Guarantees strict monotonicity and C1 smoothness with zero overshoot or ringing!
    """
    xk = np.asarray(x_knots, dtype=np.float64)
    yk = np.asarray(y_knots, dtype=np.float64)
    h = np.diff(xk)
    delta = np.diff(yk) / np.maximum(h, 1e-8)
    n = len(xk)
    d = np.zeros(n, dtype=np.float64)

    for i in range(1, n - 1):
        if delta[i - 1] * delta[i] > 0.0:
            w1 = 2.0 * h[i] + h[i - 1]
            w2 = h[i] + 2.0 * h[i - 1]
            d[i] = (w1 + w2) / (w1 / delta[i - 1] + w2 / delta[i])
        else:
            d[i] = 0.0

    d[0] = max(0.25, delta[0])
    d[-1] = max(0.25, delta[-1])

    x = np.clip(np.asarray(x_eval, dtype=np.float64), xk[0], xk[-1])
    idx = np.clip(np.searchsorted(xk, x, side="right") - 1, 0, n - 2)
    hi = h[idx]
    t = (x - xk[idx]) / np.maximum(hi, 1e-8)
    t2 = t * t
    t3 = t2 * t

    h00 = 2.0 * t3 - 3.0 * t2 + 1.0
    h10 = t3 - 2.0 * t2 + t
    h01 = -2.0 * t3 + 3.0 * t2
    h11 = t3 - t2

    out = h00 * yk[idx] + h10 * hi * d[idx] + h01 * yk[idx + 1] + h11 * hi * d[idx + 1]
    return out.astype(np.float32)


def _smooth_3d_lut_lattice(grid_3d, passes=1):
    """
    Apply gentle separable [0.18, 0.64, 0.18] smoothing across interior 3D LUT vertices while
    keeping the outer [0, 1] cube faces anchored, guaranteeing silky-smooth 10-bit gradients.
    """
    arr = grid_3d.copy()
    k0, k1 = 0.18, 0.64
    for _ in range(passes):
        tmp = arr.copy()
        tmp[1:-1, :, :, :] = k0 * arr[:-2, :, :, :] + k1 * arr[1:-1, :, :, :] + k0 * arr[2:, :, :, :]
        arr = tmp.copy()
        tmp[:, 1:-1, :, :] = k0 * arr[:, :-2, :, :] + k1 * arr[:, 1:-1, :, :] + k0 * arr[:, 2:, :, :]
        arr = tmp.copy()
        tmp[:, :, 1:-1, :] = k0 * arr[:, :, :-2, :] + k1 * arr[:, :, 1:-1, :] + k0 * arr[:, :, 2:, :]
        arr = tmp
    return np.clip(arr, 0.0, 1.0)


def _build_filmic_residual_fn(src_after_all_rgb, ref_rgb, strength=0.85, protect_skin=True):
    """
    Builds a smooth, bounded, artifact-free Filmic Residual transfer function in CIE Oklab:
    1. 5-Anchor Monotonic PCHIP Luma Curve (allows both matte black lift & crisp white recovery)
    2. 5-Band Filmic Split-Toning (Deep Shadow through Highlight tint, bounded to +-0.055 Oklab)
    3. Bayesian-Shrunk 8-Sector Circular Hue/Chroma/Luma Warper (n / (n + 60) shrinkage toward
       identity so missing hues never explode while present hues match accurately!).
    """
    s_lab = _srgb_to_oklab(src_after_all_rgb.reshape(-1, 3))
    r_lab = _srgb_to_oklab(ref_rgb.reshape(-1, 3))

    # --- 1. 5-Anchor Monotonic Filmic Luma Residual ---
    x_knots = np.array([0.0, 0.25, 0.50, 0.75, 1.0], dtype=np.float32)

    s_p02, r_p02 = float(np.percentile(s_lab[:, 0], 2)), float(np.percentile(r_lab[:, 0], 2))
    s_p98, r_p98 = float(np.percentile(s_lab[:, 0], 98)), float(np.percentile(r_lab[:, 0], 98))

    # Allow subtle matte black lift at L=0 and allow both paper-white rolloff OR crisp white recovery at L=1
    y0 = float(np.clip(_soft_cap((r_p02 - s_p02) * 0.75, 0.048) * strength, 0.0, 0.048))
    y4_delta = _soft_cap((r_p98 - s_p98) * 0.75, 0.048) * strength
    y4 = float(np.clip(1.0 + y4_delta, 0.94, 1.0))

    interior_y = []
    for x_c, half_b, max_d in ((0.25, 0.13, 0.048), (0.50, 0.15, 0.042), (0.75, 0.13, 0.048)):
        sm = (s_lab[:, 0] >= x_c - half_b) & (s_lab[:, 0] <= x_c + half_b)
        rm = (r_lab[:, 0] >= x_c - half_b) & (r_lab[:, 0] <= x_c + half_b)
        n_eff = min(int(np.sum(sm)), int(np.sum(rm)))
        if n_eff >= 20:
            shrink = n_eff / (n_eff + 50.0)
            d_loc = float(np.median(r_lab[rm, 0]) - np.median(s_lab[sm, 0]))
            delta = _soft_cap(d_loc * 0.75 * shrink * strength, max_d)
        else:
            delta = 0.0
        interior_y.append(x_c + delta)

    y_knots = np.array([y0, interior_y[0], interior_y[1], interior_y[2], y4], dtype=np.float32)
    for i in range(1, len(y_knots)):
        min_allowed = y_knots[i - 1] + 0.55 * (x_knots[i] - x_knots[i - 1])
        if y_knots[i] < min_allowed:
            y_knots[i] = min_allowed
    if y_knots[-1] > 1.0:
        y_knots = y_knots[0] + (y_knots - y_knots[0]) * ((1.0 - y_knots[0]) / max(1e-5, y_knots[-1] - y_knots[0]))

    # --- 2. 3-Zone Filmic Split-Toning (Preserves Reference Shadow/Highlight Split-Tone!) ---
    def _zone_tint_delta(lo, hi, cap):
        sm = (s_lab[:, 0] >= lo) & (s_lab[:, 0] <= hi)
        rm = (r_lab[:, 0] >= lo) & (r_lab[:, 0] <= hi)
        n_eff = min(int(np.sum(sm)), int(np.sum(rm)))
        if n_eff < 20:
            return np.zeros(2, dtype=np.float32)
        shrink = n_eff / (n_eff + 45.0)
        sc = np.sqrt(s_lab[sm, 1] ** 2 + s_lab[sm, 2] ** 2)
        rc = np.sqrt(r_lab[rm, 1] ** 2 + r_lab[rm, 2] ** 2)
        # Weight low-to-moderate chroma pixels so split-toning in tinted shadows (up to 0.08 chroma) is captured!
        ws = np.exp(-((sc / 0.085) ** 2)) + 0.18
        wr = np.exp(-((rc / 0.110) ** 2)) + 0.25
        s_mu = np.average(s_lab[sm, 1:3], axis=0, weights=ws)
        r_mu = np.average(r_lab[rm, 1:3], axis=0, weights=wr)
        raw_d = (r_mu - s_mu) * 0.88 * shrink * strength
        return np.array([_soft_cap(raw_d[0], cap), _soft_cap(raw_d[1], cap)], dtype=np.float32)

    d_sh = _zone_tint_delta(0.00, 0.38, 0.052)
    d_mid = _zone_tint_delta(0.28, 0.72, 0.032)
    d_hi = _zone_tint_delta(0.62, 0.98, 0.042)

    # --- 3. Bayesian-Shrunk 8-Sector Oklab Hue / Chroma / Luma Residual Field ---
    s_chr_all = np.sqrt(s_lab[:, 1] ** 2 + s_lab[:, 2] ** 2)
    r_chr_all = np.sqrt(r_lab[:, 1] ** 2 + r_lab[:, 2] ** 2)
    s_hue_all = (np.degrees(np.arctan2(s_lab[:, 2], s_lab[:, 1])) + 360.0) % 360.0
    r_hue_all = (np.degrees(np.arctan2(r_lab[:, 2], r_lab[:, 1])) + 360.0) % 360.0

    sector_centers = np.linspace(0.0, 315.0, 8, dtype=np.float32)
    sec_dtheta = np.zeros(8, dtype=np.float32)
    sec_cscale = np.ones(8, dtype=np.float32)
    sec_dluma = np.zeros(8, dtype=np.float32)

    for k_i, c_ang in enumerate(sector_centers):
        sd = np.minimum(np.abs(s_hue_all - c_ang), 360.0 - np.abs(s_hue_all - c_ang))
        rd = np.minimum(np.abs(r_hue_all - c_ang), 360.0 - np.abs(r_hue_all - c_ang))
        sm = (sd < 32.0) & (s_chr_all > 0.022) & (s_lab[:, 0] > 0.10) & (s_lab[:, 0] < 0.92)
        rm = (rd < 32.0) & (r_chr_all > 0.018) & (r_lab[:, 0] > 0.10) & (r_lab[:, 0] < 0.92)
        ns, nr = int(np.sum(sm)), int(np.sum(rm))
        n_eff = min(ns, nr)
        if n_eff >= 25:
            shrink = (n_eff / (n_eff + 65.0)) * strength
            sa = np.radians(s_hue_all[sm])
            ra = np.radians(r_hue_all[rm])
            sm_deg = math.degrees(math.atan2(float(np.mean(np.sin(sa))), float(np.mean(np.cos(sa))))) % 360.0
            rm_deg = math.degrees(math.atan2(float(np.mean(np.sin(ra))), float(np.mean(np.cos(ra))))) % 360.0
            d_deg = ((rm_deg - sm_deg + 180.0) % 360.0) - 180.0
            sec_dtheta[k_i] = math.radians(_soft_cap(d_deg * shrink, 22.0))

            sc_m = max(0.018, float(np.median(s_chr_all[sm])))
            rc_m = max(0.010, float(np.median(r_chr_all[rm])))
            sec_cscale[k_i] = float(np.clip(1.0 + _soft_cap(((rc_m / sc_m) - 1.0) * shrink, 0.34), 0.66, 1.34))

            dl_m = float(np.median(r_lab[rm, 0]) - np.median(s_lab[sm, 0]))
            sec_dluma[k_i] = _soft_cap(dl_m * 0.55 * shrink, 0.032)

    def apply_fn(grid_rgb):
        orig_shape = grid_rgb.shape
        flat_rgb = grid_rgb.reshape(-1, 3)
        lab = _srgb_to_oklab(flat_rgb)
        L_in = lab[:, 0]
        ab_in = lab[:, 1:3]

        L_base = _pchip_eval(x_knots, y_knots, L_in)

        # 8-Sector smooth circular interpolation for selective residual hue/chroma/luma
        chr_1d = np.sqrt(ab_in[:, 0] ** 2 + ab_in[:, 1] ** 2)
        hue_deg = (np.degrees(np.arctan2(ab_in[:, 1], ab_in[:, 0])) + 360.0) % 360.0

        d_theta = np.zeros_like(L_in)
        c_scale = np.zeros_like(L_in)
        d_lsec = np.zeros_like(L_in)
        w_tot = np.zeros_like(L_in) + 1e-6

        for k_i, c_ang in enumerate(sector_centers):
            diff = np.minimum(np.abs(hue_deg - c_ang), 360.0 - np.abs(hue_deg - c_ang))
            t = np.clip(1.0 - diff / 52.0, 0.0, 1.0)
            wk = t * t * (3.0 - 2.0 * t)
            d_theta += wk * sec_dtheta[k_i]
            c_scale += wk * sec_cscale[k_i]
            d_lsec += wk * sec_dluma[k_i]
            w_tot += wk

        d_theta /= w_tot
        c_scale /= w_tot
        d_lsec /= w_tot

        # Attenuate sector warps smoothly for near-neutrals and extreme cube corners
        chr_gate = _smoothstep_np(0.012, 0.045, chr_1d) * (1.0 - 0.55 * _smoothstep_np(0.16, 0.30, chr_1d))
        eff_theta = d_theta * chr_gate
        eff_scale = 1.0 + (c_scale - 1.0) * chr_gate
        L_out = np.clip(L_base + d_lsec * chr_gate * _smoothstep_np(0.08, 0.25, L_in) * (1.0 - _smoothstep_np(0.82, 0.98, L_in)), 0.0, 1.0)

        cos_t = np.cos(eff_theta)
        sin_t = np.sin(eff_theta)
        a_rot = (ab_in[:, 0] * cos_t - ab_in[:, 1] * sin_t) * eff_scale
        b_rot = (ab_in[:, 0] * sin_t + ab_in[:, 1] * cos_t) * eff_scale
        ab_warped = np.stack([a_rot, b_rot], axis=-1)

        # Smooth 3-zone split-toning across L_in (retains 65% shadow tint at L=0 for filmic tinted blacks!)
        w_sh = (1.0 - _smoothstep_np(0.16, 0.50, L_in))[:, np.newaxis]
        w_hi = _smoothstep_np(0.50, 0.84, L_in)[:, np.newaxis]
        w_mid = np.maximum(0.0, 1.0 - w_sh - w_hi)

        endpoint_guard = (
            (0.65 + 0.35 * _smoothstep_np(0.0, 0.14, L_in))
            * (1.0 - 0.80 * _smoothstep_np(0.86, 1.0, L_in))
        )[:, np.newaxis]

        corner_damp = (1.0 - 0.65 * _smoothstep_np(0.13, 0.28, chr_1d))[:, np.newaxis]
        tint_shift = (w_sh * d_sh + w_mid * d_mid + w_hi * d_hi) * endpoint_guard * (0.40 + 0.60 * corner_damp)

        ab_out = ab_warped + tint_shift
        matched_lab = np.concatenate([L_out[:, np.newaxis], ab_out], axis=-1)

        if protect_skin:
            smask = _skin_mask_oklab(lab)
            matched_lab = matched_lab * (1.0 - 0.60 * smask) + lab * (0.60 * smask)

        return _oklab_to_srgb(matched_lab).reshape(orig_shape)

    return apply_fn


def _apply_cube_lut_3d_np(img_rgb, cube_path):
    """Fast trilinear 3D .cube LUT evaluator in NumPy for LUT-aware parameter compensation."""
    size = None
    rows = []
    d_min = np.array([0.0, 0.0, 0.0], dtype=np.float32)
    d_max = np.array([1.0, 1.0, 1.0], dtype=np.float32)
    try:
        with open(cube_path, "r", encoding="utf-8", errors="ignore") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                up = line.upper()
                if up.startswith("LUT_3D_SIZE"):
                    size = int(line.split()[1])
                    continue
                if up.startswith("DOMAIN_MIN"):
                    pts = line.split()[1:4]
                    if len(pts) == 3:
                        d_min = np.array([float(x) for x in pts], dtype=np.float32)
                    continue
                if up.startswith("DOMAIN_MAX"):
                    pts = line.split()[1:4]
                    if len(pts) == 3:
                        d_max = np.array([float(x) for x in pts], dtype=np.float32)
                    continue
                if up[0].isalpha():
                    continue
                pts = line.split()
                if len(pts) >= 3:
                    rows.append((float(pts[0]), float(pts[1]), float(pts[2])))
    except Exception:
        return img_rgb

    if not size or len(rows) < size ** 3:
        return img_rgb

    # .cube order: R fastest, G middle, B slowest -> reshape (B, G, R, 3)
    table = np.asarray(rows[: size ** 3], dtype=np.float32).reshape((size, size, size, 3))
    span = np.maximum(d_max - d_min, 1e-6)
    coords = np.clip((img_rgb - d_min) / span, 0.0, 1.0) * (size - 1)

    r_f, g_f, b_f = coords[..., 0], coords[..., 1], coords[..., 2]
    r0 = np.clip(np.floor(r_f).astype(np.int32), 0, size - 2)
    g0 = np.clip(np.floor(g_f).astype(np.int32), 0, size - 2)
    b0 = np.clip(np.floor(b_f).astype(np.int32), 0, size - 2)
    r1, g1, b1 = r0 + 1, g0 + 1, b0 + 1

    dr = (r_f - r0)[..., np.newaxis]
    dg = (g_f - g0)[..., np.newaxis]
    db = (b_f - b0)[..., np.newaxis]

    c000 = table[b0, g0, r0]
    c001 = table[b0, g0, r1]
    c010 = table[b0, g1, r0]
    c011 = table[b0, g1, r1]
    c100 = table[b1, g0, r0]
    c101 = table[b1, g0, r1]
    c110 = table[b1, g1, r0]
    c111 = table[b1, g1, r1]

    c00 = c000 * (1.0 - dr) + c001 * dr
    c01 = c010 * (1.0 - dr) + c011 * dr
    c10 = c100 * (1.0 - dr) + c101 * dr
    c11 = c110 * (1.0 - dr) + c111 * dr

    c0 = c00 * (1.0 - dg) + c01 * dg
    c1 = c10 * (1.0 - dg) + c11 * dg
    return np.clip(c0 * (1.0 - db) + c1 * db, 0.0, 1.0)


# ==============================================================================
# 5. MAIN ENTRY POINT: DECOMPOSE REFERENCE INTO ALL 12 NODES
# ==============================================================================
def _solve_primary_and_secondary_params(src_2d, ref_2d, strength=0.85, protect_skin=True, out_srgb=False):
    """Core parametric extractor from src_2d -> ref_2d using exact DWG forward verification."""
    src_lab = _srgb_to_oklab(src_2d).reshape(-1, 3)
    ref_lab = _srgb_to_oklab(ref_2d).reshape(-1, 3)

    # --- 1. Node 03: Illuminant-Weighted White Balance (Temp & Tint) ---
    s_illum = _estimate_illuminant_ab(src_lab)
    r_illum = _estimate_illuminant_ab(ref_lab)
    delta_a = float(r_illum[0] - s_illum[0]) * strength
    delta_b = float(r_illum[1] - s_illum[1]) * strength

    # Calibrated against DWG Node 03 SetCDL Jacobian at mid-gray (+1000K -> +0.0145 Oklab b; +25 Tint -> +0.0155 Oklab a)
    raw_temp = _soft_cap(delta_b * 15500.0, 1450.0)
    raw_tint = _soft_cap(delta_a * 360.0, 38.0)
    est_temp = float(round(raw_temp / 10.0) * 10.0)
    est_tint = float(round(raw_tint, 1))

    # --- 2. Node 04: Composition-Safe Exposure (EV) & Matte Black Offset ---
    s_p02, s_p15, s_p50, s_p85, s_p97 = [float(np.percentile(src_lab[:, 0], q)) for q in (2, 15, 50, 85, 97)]
    r_p02, r_p15, r_p50, r_p85, r_p97 = [float(np.percentile(ref_lab[:, 0], q)) for q in (2, 15, 50, 85, 97)]

    # Use 3-point trimmed anchor (P15, P50, P85) damped when dynamic ranges already span full [P02..P97]
    s_anchor = max(0.14, 0.25 * s_p15 + 0.50 * s_p50 + 0.25 * s_p85)
    r_anchor = max(0.14, 0.25 * r_p15 + 0.50 * r_p50 + 0.25 * r_p85)

    # If reference has normal bright highlights (r_p97 > 0.80) while median is dark, it is low-key composition, not underexposure!
    skew_damp = 0.50 if (abs(r_p50 - s_p50) > 0.16 and abs(r_p97 - s_p97) < 0.12) else 0.82
    raw_ev = math.log2(r_anchor / s_anchor) * skew_damp * strength
    # Prevent blowing out source highlights if source already has bright P97
    max_pos_ev = max(0.25, min(0.90, (0.97 - s_p97) * 3.8 + 0.35))
    est_exposure = float(round(np.clip(_soft_cap(raw_ev, 0.90), -0.90, max_pos_ev), 2))

    # Matte black floor offset in DI space (kept subtle [-0.015..+0.024] because DI log toe is very sensitive!)
    matte_diff = (r_p02 - s_p02) * 0.11 * strength
    est_offset = float(round(np.clip(_soft_cap(matte_diff, 0.022), -0.014, 0.024), 3))

    # --- 3. Node 05: Filmic Contrast (base 1.000) ---
    s_spread = max(0.14, s_p85 - s_p15)
    r_spread = max(0.14, r_p85 - r_p15)
    raw_con_delta = ((r_spread / s_spread) - 1.0) * 0.52 * strength
    est_contrast = float(round(1.0 + np.clip(_soft_cap(raw_con_delta, 0.24), -0.18, 0.24), 3))

    # --- 4. Node 06: Saturation (base 50.00) & Vibrance split ---
    s_chr_arr = np.sqrt(src_lab[:, 1] ** 2 + src_lab[:, 2] ** 2)
    r_chr_arr = np.sqrt(ref_lab[:, 1] ** 2 + ref_lab[:, 2] ** 2)
    s_c70 = max(0.016, float(np.percentile(s_chr_arr, 70)))
    r_c70 = max(0.006, float(np.percentile(r_chr_arr, 70)))
    s_c35 = max(0.008, float(np.percentile(s_chr_arr, 35)))
    r_c35 = max(0.004, float(np.percentile(r_chr_arr, 35)))

    sat_delta = ((r_c70 / s_c70) - 1.0) * 0.68 * strength
    if protect_skin and sat_delta > 0.12:
        sat_delta = 0.12 + (sat_delta - 0.12) * 0.65
    est_saturation = float(round(50.0 * (1.0 + np.clip(_soft_cap(sat_delta, 0.36), -0.45, 0.36)), 2))

    vib_ratio_diff = ((r_c35 / s_c35) - (r_c70 / s_c70)) * 55.0 * strength
    est_vibrance = float(round(_soft_cap(vib_ratio_diff, 28.0), 1))

    params = {
        "temp": est_temp,
        "tint": est_tint,
        "exposure": est_exposure,
        "offset": est_offset,
        "contrast": est_contrast,
        "pivot": 0.336,
        "saturation": est_saturation,
        "highlights": 0.0,
        "shadows": 0.0,
        "whites": 0.0,
        "blacks": 0.0,
        "vibrance": est_vibrance,
        "hsl": {k: {"h": 0.0, "s": 0.0, "l": 0.0} for k, _, _ in _HSL_LOBES},
        "skin_prot": 65.0 if protect_skin else 35.0,
    }

    # --- 5. Simulate Exact DWG Nodes 01..06 to Extract Clean Node 09 (8-Ch HSL) ---
    after_prim = simulate_dwg_pipeline_np(src_2d, params, include_hsl=False, include_tone=False, out_srgb=out_srgb)
    params["hsl"] = _extract_8ch_hsl(after_prim, ref_2d, strength=strength, protect_skin=protect_skin)

    # --- 6. Simulate Exact DWG Nodes 01..06 + N09 to Extract Clean Node 10 (4-Zone Tone) ---
    after_hsl = simulate_dwg_pipeline_np(src_2d, params, include_hsl=True, include_tone=False, out_srgb=out_srgb)
    after_hsl_lab = _srgb_to_oklab(after_hsl).reshape(-1, 3)

    # Measure within tonal zones so composition ratios don't over-drive Tone sliders
    def _zone_luma_score(lo, hi, scale, cap):
        sm = (after_hsl_lab[:, 0] >= lo) & (after_hsl_lab[:, 0] <= hi)
        rm = (ref_lab[:, 0] >= lo) & (ref_lab[:, 0] <= hi)
        if np.sum(sm) < 25 or np.sum(rm) < 25:
            return 0.0
        diff = float(np.median(ref_lab[rm, 0]) - np.median(after_hsl_lab[sm, 0]))
        return float(round(_soft_cap(diff * scale * strength, cap), 1))

    est_blacks = float(round(_soft_cap((r_p02 - float(np.percentile(after_hsl_lab[:, 0], 2))) * 130.0 * strength, 30.0), 1))
    est_shadows = _zone_luma_score(0.12, 0.38, 135.0, 32.0)
    est_highlights = _zone_luma_score(0.62, 0.88, 135.0, 32.0)
    est_whites = float(round(_soft_cap((r_p97 - float(np.percentile(after_hsl_lab[:, 0], 97))) * 130.0 * strength, 30.0), 1))

    params.update({
        "highlights": est_highlights,
        "shadows": est_shadows,
        "whites": est_whites,
        "blacks": est_blacks,
    })
    return params


def decompose_reference_to_12nodes(
    src_img_path,
    ref_img_path,
    out_residual_cube_path=None,
    lut_catalog=None,
    strength=0.85,
    protect_skin=True,
    lut_size=33,
    lut_mode_idx=0,
    out_srgb=False,
):
    """
    Upgraded v1.2.0 Copy Preset Engine:
    - lut_mode_idx == 0 : Filmic Residual .cube on Node 12 + Full DWG Parametric N03..N10
    - lut_mode_idx == 1 : Best-matching Built-in LUT CutFlow on Node 12 + LUT-Compensated N03..N10
                          (prevents double-contrast & double-saturation when pairing with creative LUTs!)
    - lut_mode_idx == 2 : Pure Parametric Nodes N03..N10 only (no LUT touched on Node 12)
    """
    if not HAS_IMAGE_DEPS:
        raise RuntimeError("Python packages 'numpy' and 'pillow' are not installed in DaVinci Resolve's Python environment.")

    src_2d = _load_rgb_2d(src_img_path, max_dim=256)
    ref_2d = _load_rgb_2d(ref_img_path, max_dim=256)
    fx_flags = _detect_post_fx_heuristics(src_2d, ref_2d)

    # 1. Solve initial full DWG parameters (N03..N10)
    params = _solve_primary_and_secondary_params(
        src_2d, ref_2d, strength=strength, protect_skin=protect_skin, out_srgb=out_srgb
    )
    params.update(fx_flags)

    # 2. Rank Top-3 Built-in CutFlow_xxxxxx LUT presets against the FULL desired look
    #    on the 4x4x4 (64-patch) canonical Oklab test grid!
    top_lut_matches = []
    if lut_catalog is not None:
        p4 = np.array([0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0], dtype=np.float32)
        bg, gg, rg = np.meshgrid(p4, p4, p4, indexing="ij")
        test_64 = np.stack([rg.ravel(), gg.ravel(), bg.ravel()], axis=-1)
        # Combine full parametric DWG grade + residual on the 64-patch identity cube to get exact target look
        graded_64 = simulate_dwg_pipeline_np(test_64, params, include_hsl=True, include_tone=True, out_srgb=out_srgb)
        after_all_src = simulate_dwg_pipeline_np(src_2d, params, include_hsl=True, include_tone=True, out_srgb=out_srgb)
        res_for_match = _build_filmic_residual_fn(after_all_src, ref_2d, strength=strength, protect_skin=protect_skin)
        target_64 = res_for_match(graded_64)
        top_lut_matches = lut_catalog.match_top_k_luts(target_64, top_k=3)

    # 3. If Mode 1 (Auto-Match Built-in LUT CutFlow) is active, compensate N03..N10 for the chosen LUT!
    #    Wait: If a built-in LUT adds +15% contrast & warm tone on Node 12, applying raw N03..N10 BEFORE it
    #    would double the warmth and contrast! By passing src_2d through the matched LUT first and solving
    #    gentle corrective deltas (at 0.55x damping), N03..N10 + N12 Built-in LUT match the reference harmoniously!
    if lut_mode_idx == 1 and top_lut_matches:
        best_lut_path = top_lut_matches[0]["abs_path"]
        src_with_lut = _apply_cube_lut_3d_np(src_2d, best_lut_path)
        comp_params = _solve_primary_and_secondary_params(
            src_with_lut, ref_2d, strength=strength * 0.65, protect_skin=protect_skin, out_srgb=out_srgb
        )
        comp_params.update(fx_flags)
        params = comp_params

    # 4. Simulate ALL active nodes (N01..N11 including N09 HSL & N10 Tone!) to bake ONLY the true residual for Mode 0
    src_after_all = simulate_dwg_pipeline_np(
        src_2d, params, include_hsl=True, include_tone=True, out_srgb=out_srgb
    )
    residual_fn = _build_filmic_residual_fn(
        src_after_all,
        ref_2d,
        strength=strength,
        protect_skin=protect_skin,
    )

    written_cube = None
    if out_residual_cube_path:
        lin = np.linspace(0.0, 1.0, lut_size, dtype=np.float32)
        b_g, g_g, r_g = np.meshgrid(lin, lin, lin, indexing="ij")
        id_grid = np.stack([r_g.ravel(), g_g.ravel(), b_g.ravel()], axis=-1)
        out_3d = np.clip(residual_fn(id_grid), 0.0, 1.0).reshape((lut_size, lut_size, lut_size, 3))
        # Smooth interior 3D lattice so sky & skin gradients have zero banding
        out_3d = _smooth_3d_lut_lattice(out_3d, passes=1)
        out_grid = out_3d.reshape(-1, 3)

        os.makedirs(os.path.dirname(out_residual_cube_path), exist_ok=True)
        cube_title = os.path.splitext(format_cutflow_lut_filename(os.path.basename(out_residual_cube_path)))[0]
        with open(out_residual_cube_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(f'TITLE "{cube_title}"\n')
            f.write("# CutFlow Studio v1.4 - Post-CST Rec.709 / sRGB Creative Residual\n")
            f.write(f"LUT_3D_SIZE {lut_size}\n")
            f.write("DOMAIN_MIN 0.0 0.0 0.0\n")
            f.write("DOMAIN_MAX 1.0 1.0 1.0\n\n")
            lines = [f"{r:.6f} {g:.6f} {b:.6f}\n" for r, g, b in out_grid]
            f.writelines(lines)
        written_cube = out_residual_cube_path

    # Build beginner-friendly English Reference Match recipe summary
    active_hsl_names = []
    ch_label_map = {k: lbl.split("(")[0].strip() for k, lbl in HSL_CHANNELS}
    for ch_k, ch_vals in (params.get("hsl") or {}).items():
        mag = abs(ch_vals.get("h", 0)) + abs(ch_vals.get("s", 0)) + abs(ch_vals.get("l", 0))
        if mag >= 8:
            active_hsl_names.append((mag, ch_label_map.get(ch_k, ch_k)))
    active_hsl_names.sort(reverse=True)
    hsl_tag = ", ".join(nm for _, nm in active_hsl_names[:2]) if active_hsl_names else "Neutral"

    lut_tag = "None"
    if lut_mode_idx == 0 and written_cube:
        lut_tag = os.path.splitext(os.path.basename(written_cube))[0]
    elif lut_mode_idx == 1 and top_lut_matches:
        lut_tag = top_lut_matches[0]["cutflow_name"]

    recipe_summary = (
        f"WB {params['temp']:+.0f}K | Exp {params['exposure']:+.2f} | "
        f"Con {params['contrast']:.2f} | Sat {params['saturation']:.0f} | "
        f"HSL: {hsl_tag} | LUT: {lut_tag}"
    )

    return {
        "params": params,
        "top_lut_matches": top_lut_matches,
        "residual_cube_path": written_cube,
        "recipe_summary": recipe_summary,
    }


def bake_full_grade_to_cutflow_cube(out_cube_path, state, node12_cube_path="", lut_size=33, out_srgb=False):
    """
    Bake the active clip's post-CST look (Primary + HSL + Tone + optional Creative LUT) into a standalone
    33^3 `CutFlow_xxxxxx.cube` file so users can save any manual or Reference Match grade as a LUT!
    """
    if not HAS_IMAGE_DEPS:
        return None
    lin = np.linspace(0.0, 1.0, lut_size, dtype=np.float32)
    b_g, g_g, r_g = np.meshgrid(lin, lin, lin, indexing="ij")
    id_grid = np.stack([r_g.ravel(), g_g.ravel(), b_g.ravel()], axis=-1)

    graded = simulate_dwg_pipeline_np(
        id_grid,
        state,
        include_hsl=bool(state.get("hsl_on", True)),
        include_tone=bool(state.get("tone_on", True)),
        out_srgb=out_srgb,
    )
    if node12_cube_path and os.path.isfile(node12_cube_path) and bool(state.get("lut_on", True)):
        graded = _apply_cube_lut_3d_np(graded, node12_cube_path)

    graded = np.clip(graded, 0.0, 1.0)
    os.makedirs(os.path.dirname(os.path.abspath(out_cube_path)), exist_ok=True)
    cube_title = os.path.splitext(format_cutflow_lut_filename(os.path.basename(out_cube_path)))[0]
    with open(out_cube_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f'TITLE "{cube_title}"\n')
        f.write("# CutFlow Studio v1.4 - Saved CutFlow_xxxxxx 3D LUT\n")
        f.write(f"LUT_3D_SIZE {lut_size}\n")
        f.write("DOMAIN_MIN 0.0 0.0 0.0\n")
        f.write("DOMAIN_MAX 1.0 1.0 1.0\n\n")
        f.writelines(f"{r:.6f} {g:.6f} {b:.6f}\n" for r, g, b in graded)
    return out_cube_path
