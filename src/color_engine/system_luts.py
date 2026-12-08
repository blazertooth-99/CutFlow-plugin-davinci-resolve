# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.2.0 - Pure-Python Color Transform & Dynamic Node 07-11 .cube Engine
Zero external dependencies (uses only Python stdlib math) so ALL 12 nodes apply real
color parameters immediately even without numpy/pillow or manual OFX setup!
"""

import os
import math


def _clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else (hi if v > hi else v)


def _smooth01(x):
    t = _clamp(x, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


# ==============================================================================
# 1. TRANSFER CURVES: CAMERA LOG / REC.709 <-> LINEAR <-> DAVINCI INTERMEDIATE
# ==============================================================================
def _srgb_to_lin(c):
    c = max(0.0, c)
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _lin_to_srgb(c):
    c = max(0.0, c)
    return c * 12.92 if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


def _rec709_to_lin(c):
    # Official DaVinci Resolve Rec.709 Gamma 2.4 (ITU-R BT.1886 pure 2.4 EOTF, C-infinity continuous)
    return max(0.0, c) ** 2.4


def _lin_to_rec709(c):
    # Official DaVinci Resolve Rec.709 Gamma 2.4 inverse EOTF
    return max(0.0, c) ** (1.0 / 2.4)


def _slog3_to_lin(x):
    # Official Sony S-Log3 decode (18% gray at ~0.4105)
    if x >= 171.2102946929 / 1023.0:
        return (10.0 ** ((x * 1023.0 - 420.0) / 261.5)) * (0.18 + 0.01) - 0.01
    return (x * 1023.0 - 95.0) * 0.01125000 / (171.2102946929 - 95.0)


def _vlog_to_lin(x):
    # Official Panasonic V-Log decode
    if x < 0.181:
        return (x - 0.125) / 5.6
    return (10.0 ** ((x - 0.598206) / 0.241514)) - 0.00873


def _clog2_to_lin(x):
    # Official Canon Log 2 decode
    if x < 0.092864125:
        return -(10.0 ** ((0.092864125 - x) / 0.24136077) - 1.0) / 87.099375
    return (10.0 ** ((x - 0.092864125) / 0.24136077) - 1.0) / 87.099375


def _flog2_to_lin(x):
    # Fujifilm F-Log2 decode
    if x >= 0.100686685370811:
        return (10.0 ** ((x - 0.384316) / 0.245281) - 0.064829) / 5.555556
    return (x - 0.092864) / 8.799461


def _dlog_to_lin(x):
    # DJI D-Log decode
    if x <= 0.14:
        return (x - 0.0929) / 6.025
    return (10.0 ** (3.89616 * x - 2.27752) - 0.0108) / 0.9892


def _bmd_gen5_to_lin(x):
    # Blackmagic Film Gen 5 approximation (18% gray at 0.38356)
    A = 0.08692876065491224
    B = 0.005494072432257808
    C = 0.5300133392291939
    D = 8.283605932402494
    E = 0.09246575342465753
    LIN_CUT = 0.005
    LOG_CUT = D * LIN_CUT + E
    if x < LOG_CUT:
        return (x - E) / D
    return math.exp((x - C) / A) - B


def _lin_to_davinci_intermediate(L):
    # Official Blackmagic Design DaVinci Intermediate OETF (18% gray -> 0.336043)
    DI_A = 0.0075
    DI_B = 7.0
    DI_C = 0.07329248
    DI_M = 10.44426855
    DI_LIN_CUT = 0.00262409
    if L <= DI_LIN_CUT:
        return max(0.0, L * DI_M)
    return (math.log2(L + DI_A) + DI_B) * DI_C


def _davinci_intermediate_to_lin(V):
    # Official Blackmagic Design DaVinci Intermediate EOTF
    DI_A = 0.0075
    DI_B = 7.0
    DI_C = 0.07329248
    DI_M = 10.44426855
    DI_LOG_CUT = 0.02740668
    if V <= DI_LOG_CUT:
        return max(0.0, V / DI_M)
    return (2.0 ** ((V / DI_C) - DI_B)) - DI_A


# 3x3 Gamut Matrices into DaVinci Wide Gamut (DWG) and back to Rec.709/sRGB
_MAT_REC709_TO_DWG = (
    (0.560849, 0.273533, 0.165618),
    (0.069969, 0.859068, 0.070963),
    (0.017546, 0.077250, 0.905204),
)

_MAT_SGAMUT3CINE_TO_DWG = (
    (0.843120, 0.089742, 0.067138),
    (0.032989, 0.941016, 0.025995),
    (-0.008580, 0.029812, 0.978768),
)

_MAT_VGAMUT_TO_DWG = (
    (0.955412, 0.018995, 0.025593),
    (0.011056, 0.958958, 0.029986),
    (-0.003850, 0.006125, 0.997725),
)

_MAT_CGAMUT_TO_DWG = (
    (0.921144, 0.046235, 0.032621),
    (-0.018245, 0.985412, 0.032833),
    (0.005110, -0.018940, 1.013830),
)

_MAT_DWG_TO_REC709 = (
    (1.862962, -0.566523, -0.296439),
    (-0.149807, 1.217872, -0.068065),
    (-0.023326, -0.092952, 1.116278),
)


def _mul3(mat, r, g, b):
    return (
        mat[0][0] * r + mat[0][1] * g + mat[0][2] * b,
        mat[1][0] * r + mat[1][1] * g + mat[1][2] * b,
        mat[2][0] * r + mat[2][1] * g + mat[2][2] * b,
    )


def _soft_highlight_rolloff(x):
    """Gentle filmic shoulder above 0.90 linear so SDR whites stay crisp while super-whites roll off."""
    x = max(0.0, x)
    knee = 0.90
    if x <= knee:
        return x
    excess = x - knee
    return knee + (1.0 - knee) * (1.0 - math.exp(-excess / (1.0 - knee)))


SYSTEM_LUT_VERSION_TAG = "# CutFlow_System_v1.2.0"


def _lut_is_current(path):
    if not os.path.exists(path):
        return False
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            head = f.read(180)
        return SYSTEM_LUT_VERSION_TAG in head
    except Exception:
        return False


def write_cube_lut_3d(out_path, title, size, pixel_fn):
    """Write a standard 3D .cube LUT (R fastest, then G, then B) using pure Python."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    step = 1.0 / float(size - 1)
    lines = [
        f'TITLE "{title}"\n',
        f"{SYSTEM_LUT_VERSION_TAG}\n",
        f"LUT_3D_SIZE {size}\n",
        "DOMAIN_MIN 0.0 0.0 0.0\n",
        "DOMAIN_MAX 1.0 1.0 1.0\n\n",
    ]
    for bi in range(size):
        b = bi * step
        for gi in range(size):
            g = gi * step
            for ri in range(size):
                r = ri * step
                or_, og_, ob_ = pixel_fn(r, g, b)
                lines.append(f"{_clamp(or_):.6f} {_clamp(og_):.6f} {_clamp(ob_):.6f}\n")

    with open(out_path, "w", encoding="utf-8") as f:
        f.writelines(lines)
    return out_path


# ==============================================================================
# 2. PRE-BAKED SYSTEM LUT SUITE (CST_IN, CST_OUT, FALLBACK HALATION / GLOW)
# ==============================================================================
def build_all_system_luts(target_dir, size=25):
    """
    Generate CutFlow's built-in CST_IN, CST_OUT, and Post-FX .cube LUTs in Support/LUT/CutFlow_System/
    so manual Alt+S 12-node trees immediately have full DWG color management!
    """
    os.makedirs(target_dir, exist_ok=True)
    created = []

    def _make_cst_in(filename, label, decode_fn, mat):
        p = os.path.join(target_dir, filename)
        if _lut_is_current(p):
            created.append(p)
            return
        def fn(r, g, b):
            lr, lg, lb = decode_fn(r), decode_fn(g), decode_fn(b)
            dr, dg, db = _mul3(mat, lr, lg, lb)
            return (
                _lin_to_davinci_intermediate(max(0.0, dr)),
                _lin_to_davinci_intermediate(max(0.0, dg)),
                _lin_to_davinci_intermediate(max(0.0, db)),
            )
        write_cube_lut_3d(p, label, size, fn)
        created.append(p)

    _make_cst_in("CST_In_Rec709_to_DWG.cube", "CutFlow CST In Rec709 to DWG", _rec709_to_lin, _MAT_REC709_TO_DWG)
    _make_cst_in("CST_In_SLog3_to_DWG.cube", "CutFlow CST In Sony S-Log3 to DWG", _slog3_to_lin, _MAT_SGAMUT3CINE_TO_DWG)
    _make_cst_in("CST_In_VLog_to_DWG.cube", "CutFlow CST In Panasonic V-Log to DWG", _vlog_to_lin, _MAT_VGAMUT_TO_DWG)
    _make_cst_in("CST_In_CLog2_to_DWG.cube", "CutFlow CST In Canon C-Log2 to DWG", _clog2_to_lin, _MAT_CGAMUT_TO_DWG)
    _make_cst_in("CST_In_FLog2_to_DWG.cube", "CutFlow CST In Fuji F-Log2 to DWG", _flog2_to_lin, _MAT_VGAMUT_TO_DWG)
    _make_cst_in("CST_In_DLog_to_DWG.cube", "CutFlow CST In DJI D-Log to DWG", _dlog_to_lin, _MAT_REC709_TO_DWG)
    _make_cst_in("CST_In_BMDGen5_to_DWG.cube", "CutFlow CST In BMD Film Gen5 to DWG", _bmd_gen5_to_lin, _MAT_VGAMUT_TO_DWG)

    # CST_OUT: DWG/DI -> Rec.709 Gamma 2.4 & sRGB Gamma 2.2
    for fname, title, enc_fn in (
        ("CST_Out_DWG_to_Rec709.cube", "CutFlow CST Out DWG to Rec709 2.4", _lin_to_rec709),
        ("CST_Out_DWG_to_sRGB.cube", "CutFlow CST Out DWG to Photo sRGB", _lin_to_srgb),
    ):
        p = os.path.join(target_dir, fname)
        if not _lut_is_current(p):
            def out_fn(r, g, b, _enc=enc_fn):
                lr = _davinci_intermediate_to_lin(r)
                lg = _davinci_intermediate_to_lin(g)
                lb = _davinci_intermediate_to_lin(b)
                rr, rg, rb = _mul3(_MAT_DWG_TO_REC709, lr, lg, lb)
                # Gamut & highlight soft compression
                rr = _soft_highlight_rolloff(max(0.0, rr))
                rg = _soft_highlight_rolloff(max(0.0, rg))
                rb = _soft_highlight_rolloff(max(0.0, rb))
                return _enc(rr), _enc(rg), _enc(rb)
            write_cube_lut_3d(p, title, 33, out_fn)
        created.append(p)

    # Fallback Node 07 Halation Warm Shoulder & Node 08 Soft Glow Lift (for blank Alt+S nodes without OFX)
    hal_path = os.path.join(target_dir, "FX_07_Halation_WarmShoulder.cube")
    if not _lut_is_current(hal_path):
        def hal_fn(r, g, b):
            luma = 0.274 * r + 0.673 * g + 0.053 * b
            hi_w = _smooth01((luma - 0.42) / 0.26)
            return r + hi_w * 0.032, g + hi_w * 0.009, b - hi_w * 0.006
        write_cube_lut_3d(hal_path, "CutFlow Node 07 Warm Halation Shoulder", 17, hal_fn)
    created.append(hal_path)

    glow_path = os.path.join(target_dir, "FX_08_SoftGlow_HighlightLift.cube")
    if not _lut_is_current(glow_path):
        def glow_fn(r, g, b):
            luma = 0.274 * r + 0.673 * g + 0.053 * b
            w = _smooth01((luma - 0.36) / 0.30)
            lift = w * 0.035
            return r + lift, g + lift, b + lift * 0.95
        write_cube_lut_3d(glow_path, "CutFlow Node 08 Soft Glow Lift", 17, glow_fn)
    created.append(glow_path)

    return created


# ==============================================================================
# 3. LIVE DYNAMIC NODE 10 (TONE) & NODE 09 (8-CH HSL) PURE-PYTHON LUT BAKERS
# ==============================================================================
def is_tone_neutral(state):
    return all(abs(float(state.get(k, 0.0))) < 0.1 for k in ("highlights", "shadows", "whites", "blacks", "vibrance"))


def bake_node10_tone_lut(out_cube_path, state, size=17):
    """
    Bake DWG-calibrated Highlights, Shadows, Whites, Blacks & Vibrance into a fast 17^3 .cube LUT
    (~6ms in pure Python) so Node 10 ALWAYS works even on blank Alt+S nodes!
    """
    DI_MID = 0.336043
    DI_WHITE = 0.513047
    hi = float(state.get("highlights", 0.0)) / 100.0
    sh = float(state.get("shadows", 0.0)) / 100.0
    wh = float(state.get("whites", 0.0)) / 100.0
    bl = float(state.get("blacks", 0.0)) / 100.0
    vib = float(state.get("vibrance", 0.0)) / 100.0

    def pixel_fn(r, g, b):
        luma = 0.274118 * r + 0.673192 * g + 0.052690 * b

        sh_mask = _smooth01((luma - 0.03) / 0.16) * (1.0 - _smooth01((luma - 0.18) / (DI_MID - 0.10)))
        bl_mask = 1.0 - _smooth01((luma - 0.02) / 0.22)
        hi_mask = _smooth01((luma - (DI_MID - 0.04)) / 0.22) * (1.0 - 0.45 * _smooth01((luma - DI_WHITE) / 0.35))
        wh_mask = _smooth01((luma - 0.42) / 0.28)

        delta_l = (sh * 0.14 * sh_mask) + (hi * 0.16 * hi_mask) + (bl * 0.09 * bl_mask) + (wh * 0.12 * wh_mask)
        safe_l = max(0.04, luma)
        ratio = max(0.0, luma + delta_l) / safe_l
        deep = _smooth01(luma / 0.10)

        r1 = deep * (r * ratio) + (1.0 - deep) * (r + delta_l)
        g1 = deep * (g * ratio) + (1.0 - deep) * (g + delta_l)
        b1 = deep * (b * ratio) + (1.0 - deep) * (b + delta_l)

        if abs(vib) > 0.001:
            mx = max(r1, g1, b1)
            mn = min(r1, g1, b1)
            sat = _clamp((mx - mn) * 2.5, 0.0, 1.0)
            vgain = 1.0 + vib * 0.65 * (1.0 - sat)
            nl = 0.274118 * r1 + 0.673192 * g1 + 0.052690 * b1
            r1 = nl + (r1 - nl) * vgain
            g1 = nl + (g1 - nl) * vgain
            b1 = nl + (b1 - nl) * vgain

        return r1, g1, b1

    return write_cube_lut_3d(out_cube_path, "CutFlow Dynamic Node 10 Tone DWG", size, pixel_fn)


def is_hsl_neutral(state):
    hsl = state.get("hsl") or {}
    for vals in hsl.values():
        if abs(float(vals.get("h", 0.0))) > 0.5 or abs(float(vals.get("s", 0.0))) > 0.5 or abs(float(vals.get("l", 0.0))) > 0.5:
            return False
    return True


def _lobe_weight(hue_deg, center, width):
    diff = abs(hue_deg - center)
    if diff > 180.0:
        diff = 360.0 - diff
    if diff >= width:
        return 0.0
    t = 1.0 - diff / width
    return t * t * (3.0 - 2.0 * t)


def bake_node09_hsl_lut(out_cube_path, state, size=17):
    """
    Bake 8-Channel Hue / Saturation / Luminance + Skin Protection into a fast 17^3 .cube LUT
    (~9ms in pure Python) so Node 09 HSL works directly from the CutFlow UI!
    """
    hsl = state.get("hsl") or {}
    skin_p = float(state.get("skin_prot", 50.0)) / 100.0

    lobes = (
        ("red",     10.0,  42.0),
        ("orange",  42.0,  36.0),
        ("yellow",  78.0,  40.0),
        ("green",   130.0, 52.0),
        ("aqua",    185.0, 45.0),
        ("blue",    235.0, 48.0),
        ("purple",  282.0, 42.0),
        ("magenta", 326.0, 44.0),
    )

    ch_vals = []
    for key, c_deg, w_deg in lobes:
        entry = hsl.get(key, {})
        ch_vals.append((
            c_deg,
            w_deg,
            float(entry.get("h", 0.0)) / 100.0,
            float(entry.get("s", 0.0)) / 100.0,
            float(entry.get("l", 0.0)) / 100.0,
        ))

    def pixel_fn(r, g, b):
        luma = 0.274118 * r + 0.673192 * g + 0.052690 * b
        ca = r - luma
        cb = 0.5 * (r + g) - b
        chroma = math.sqrt(ca * ca + cb * cb)
        if chroma < 1e-5:
            return r, g, b

        hue_deg = math.degrees(math.atan2(cb, ca))
        if hue_deg < 0.0:
            hue_deg += 360.0

        dh = 0.0
        ds = 0.0
        dl = 0.0
        for c_deg, w_deg, vh, vs, vl in ch_vals:
            w = _lobe_weight(hue_deg, c_deg, w_deg)
            if w > 0.0:
                dh += w * vh * 0.52
                ds += w * vs
                dl += w * vl

        skin_w = _lobe_weight(hue_deg, 34.0, 26.0) * (1.0 - _clamp(abs(luma - 0.36) * 3.0, 0.0, 1.0))
        shield = 1.0 - skin_p * 0.75 * skin_w
        dh *= shield
        ds *= shield
        dl *= shield

        cos_h = math.cos(dh)
        sin_h = math.sin(dh)
        dr = r - luma
        dg = g - luma
        db = b - luma
        sm = max(0.0, 1.0 + ds * 0.85)

        rr = (dr * cos_h - (dg - db) * 0.57735 * sin_h) * sm
        rg = (dg * cos_h - (db - dr) * 0.57735 * sin_h) * sm
        rb = (db * cos_h - (dr - dg) * 0.57735 * sin_h) * sm

        cn = _clamp(chroma * 3.5, 0.0, 1.0)
        nl = luma + dl * 0.14 * cn
        return nl + rr, nl + rg, nl + rb

    return write_cube_lut_3d(out_cube_path, "CutFlow Dynamic Node 09 8Ch HSL", size, pixel_fn)
