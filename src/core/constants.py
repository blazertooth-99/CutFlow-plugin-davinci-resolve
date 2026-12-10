# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.3.2 - Constants, 12-Node Atomic Labels, Camera CST Profiles & DaVinci Scales
"""

import os
import re
import platform
import tempfile

PLUGIN_NAME = "CutFlow Studio"
PLUGIN_VERSION = "1.3.2"
METADATA_STATE_KEY = "CutFlow_State_v1"

# ==============================================================================
# 12-NODE ATOMIC PIPELINE INDICES (1-BASED)
# ==============================================================================
NODE_CST_IN = 1
NODE_NR = 2
NODE_WB = 3
NODE_EXPOSURE = 4
NODE_CONTRAST = 5
NODE_SATURATION = 6
NODE_HALATION = 7
NODE_GLOW = 8
NODE_HSL = 9
NODE_TONE = 10
NODE_CST_OUT = 11
NODE_LUT = 12

TOTAL_PIPELINE_NODES = 12
HEAVY_FX_NODES = (NODE_NR, NODE_HALATION, NODE_GLOW)

# Clean, beginner-friendly labels shown directly on each Node in DaVinci Resolve's Node Graph
NODE_LABELS = {
    NODE_CST_IN: "CST IN",
    NODE_NR: "DENOISE (NR)",
    NODE_WB: "WHITE BALANCE",
    NODE_EXPOSURE: "EXPOSURE",
    NODE_CONTRAST: "CONTRAST",
    NODE_SATURATION: "SATURATION",
    NODE_HALATION: "HALATION",
    NODE_GLOW: "GLOW",
    NODE_HSL: "HSL COLOR",
    NODE_TONE: "TONE",
    NODE_CST_OUT: "CST OUT",
    NODE_LUT: "CREATIVE LUT",
}

# Helpful parameter hints per node (used in tooltips & diagnostics)
NODE_PARAM_HINTS = {
    NODE_CST_IN: "Konversi Kamera -> DaVinci Wide Gamut",
    NODE_NR: "Noise Reduction (Penghalus Bintik)",
    NODE_WB: "Temp & Tint (Suhu Warna)",
    NODE_EXPOSURE: "Exposure & Offset (Terang/Gelap)",
    NODE_CONTRAST: "Contrast & Pivot 0.336",
    NODE_SATURATION: "Saturation (Kepekatan Warna)",
    NODE_HALATION: "Film Halation (Efek Cahaya Film)",
    NODE_GLOW: "Soft Glow (Pendaran Cahaya Halus)",
    NODE_HSL: "8 Warna Spesifik + Pelindung Kulit",
    NODE_TONE: "Highlight, Shadow, White, Black, Vibrance",
    NODE_CST_OUT: "DaVinci Wide Gamut -> Rec.709 / sRGB",
    NODE_LUT: "Slot LUT CutFlow_xxxxxx",
}

HSL_CHANNELS = (
    ("red", "Merah (Red)"),
    ("orange", "Kulit (Orange)"),
    ("yellow", "Kuning (Yellow)"),
    ("green", "Hijau (Green)"),
    ("aqua", "Toska (Aqua)"),
    ("blue", "Biru (Blue)"),
    ("purple", "Ungu (Purple)"),
    ("magenta", "Pink (Magenta)"),
)

SYNC_TARGET_MODES = (
    ("photo_album", "Photo Album"),
    ("video_timeline", "Timeline"),
)

CATEGORY_FRIENDLY_NAMES = {
    "01_Dark_Aesthetic": "Dark Aesthetic",
    "02_Dazzcam_Inspired": "Dazzcam",
    "03_Fuji_Film_Inspired": "Fuji Film",
    "04_Digicam": "Digicam",
    "05_Moody_Grain": "Moody Grain",
    "06_Cozy_Cafe": "Cozy Cafe",
    "07_Retro": "Retro",
    "08_Vintage": "Vintage",
    "09_Portrait_Preset": "Portrait",
    "10_Landscape": "Landscape",
    "11_Travel": "Travel",
    "12_Cinematic_Viral": "Cinematic Viral",
    "13_ThreadLUT": "Thread LUT",
    "14_Custom_CutFlow": "LUT Saya (Custom)",
}

STILL_PHOTO_EXTENSIONS = (
    ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp", ".heic", ".heif",
    ".dng", ".cr2", ".cr3", ".arw", ".nef", ".nrw", ".raf", ".orf", ".rw2", ".pef", ".srw",
)

VIDEO_MEDIA_EXTENSIONS = (
    ".mov", ".mp4", ".mxf", ".braw", ".r3d", ".ari", ".avi", ".mkv", ".mts", ".m2ts", ".mpg", ".webm",
)

# ==============================================================================
# DAVINCI RESOLVE STANDARD PARAMETER SCALES & DEFAULTS
# ==============================================================================
PARAM_SPECS = {
    "temp":       {"min": -4000.0, "max": 4000.0, "default": 0.0,   "step": 10.0,  "fmt": "{:+.0f}"},
    "tint":       {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 0.5,   "fmt": "{:+.1f}"},
    "exposure":   {"min": -4.00,   "max": 4.00,   "default": 0.00,  "step": 0.01,  "fmt": "{:+.2f}"},
    "offset":     {"min": -0.100,  "max": 0.100,  "default": 0.000, "step": 0.001, "fmt": "{:+.3f}"},
    "contrast":   {"min": 0.000,   "max": 2.000,  "default": 1.000, "step": 0.005, "fmt": "{:.3f}"},
    "pivot":      {"min": 0.100,   "max": 0.900,  "default": 0.336, "step": 0.002, "fmt": "{:.3f}"},
    "saturation": {"min": 0.00,    "max": 100.00, "default": 50.00, "step": 0.25,  "fmt": "{:.2f}"},
    # Node 10 Tone Recovery
    "highlights": {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 0.5,   "fmt": "{:+.1f}"},
    "shadows":    {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 0.5,   "fmt": "{:+.1f}"},
    "whites":     {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 0.5,   "fmt": "{:+.1f}"},
    "blacks":     {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 0.5,   "fmt": "{:+.1f}"},
    "vibrance":   {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 0.5,   "fmt": "{:+.1f}"},
    # Node 09 Per-Channel HSL (-100..+100)
    "hsl_hue":    {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 1.0,   "fmt": "{:+.0f}"},
    "hsl_sat":    {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 1.0,   "fmt": "{:+.0f}"},
    "hsl_lum":    {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 1.0,   "fmt": "{:+.0f}"},
    "skin_prot":  {"min": 0.0,     "max": 100.0,  "default": 50.0,  "step": 1.0,   "fmt": "{:.0f}"},
}


def make_default_hsl_dict():
    return {ch_key: {"h": 0.0, "s": 0.0, "l": 0.0} for ch_key, _ in HSL_CHANNELS}


def make_default_clip_state():
    """Return a clean DaVinci-standard default state dictionary for a clip/photo."""
    return {
        "version": PLUGIN_VERSION,
        "template_id": "full_postprod",
        "camera_profile": "Standar / Non-LOG (Rec.709)",
        "cst_ofx_ready": False,
        # Primary Atomic Nodes (N03 - N06)
        "temp": 0.0,
        "tint": 0.0,
        "exposure": 0.00,
        "offset": 0.000,
        "contrast": 1.000,
        "pivot": 0.336,
        "saturation": 50.00,
        # Node 10 Tone Controls
        "highlights": 0.0,
        "shadows": 0.0,
        "whites": 0.0,
        "blacks": 0.0,
        "vibrance": 0.0,
        # Node 09 8-Channel HSL Controls
        "hsl": make_default_hsl_dict(),
        "skin_prot": 50.0,
        # Node Bypass States
        "nr_on": False,
        "halation_on": False,
        "glow_on": False,
        "hsl_on": True,
        "tone_on": True,
        "lut_on": True,
        # Dual-Editing Per-Node Manual Locks
        "lock_wb": False,
        "lock_exp": False,
        "lock_con": False,
        "lock_sat": False,
        "lock_hsl": False,
        "lock_tone": False,
        "lock_lut": False,
        # Active LUT tracking (Node 12)
        "lut_category": "",
        "lut_rel_path": "",
    }


def format_cutflow_lut_filename(raw_name):
    """
    Standardize any custom or preset LUT name into the `CutFlow_xxxxxx.cube` template
    without duplicate `CutFlow_CutFlow_` prefixes.
    """
    stem = os.path.splitext(os.path.basename(str(raw_name or "Preset").strip()))[0]
    stem = re.sub(r"^(?:CutFlow[_\-\s]*)+", "", stem, flags=re.IGNORECASE).strip()
    parts = [p for p in re.split(r"[^A-Za-z0-9]+", stem) if p]
    if not parts:
        parts = ["Custom"]
    normalized = []
    for p in parts:
        if p.isupper() or any(ch.isdigit() for ch in p):
            normalized.append(p if any(c.isupper() for c in p) else p.capitalize())
        else:
            normalized.append(p[0].upper() + p[1:])
    body = "_".join(normalized)[:48].strip("_") or "Custom"
    return f"CutFlow_{body}.cube"


# ==============================================================================
# DIRECTORY & SYSTEM PATH RESOLUTION
# ==============================================================================
def _resolve_writable_work_dir():
    preferred = os.path.join(os.path.expanduser("~"), "CutFlow_Studio")
    fallback = os.path.join(tempfile.gettempdir(), "CutFlow_Studio")
    for cand in (preferred, fallback):
        try:
            os.makedirs(cand, exist_ok=True)
            probe = os.path.join(cand, ".wtest")
            with open(probe, "w", encoding="utf-8") as f:
                f.write("1")
            os.remove(probe)
            return cand
        except OSError:
            continue
    return preferred


USER_WORK_DIR = _resolve_writable_work_dir()
MASTER_TEMPLATES_DIR = os.path.join(USER_WORK_DIR, "Master_Templates")
PRESETS_DIR = os.path.join(USER_WORK_DIR, "Presets")
STATE_CACHE_DIR = os.path.join(USER_WORK_DIR, "State_Cache")
TEMP_DIR = os.path.join(USER_WORK_DIR, "Temp")
USER_CUSTOM_LUTS_DIR = os.path.join(USER_WORK_DIR, "Custom_LUTs")

if platform.system() == "Darwin":
    RESOLVE_LUT_ROOT = "/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT"
    RESOLVE_SCRIPTS_UTIL = "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility"
else:
    RESOLVE_LUT_ROOT = r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\LUT"
    RESOLVE_SCRIPTS_UTIL = r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Fusion\Scripts\Utility"

INSTALLED_CUTFLOW_LUT_DIR = os.path.join(RESOLVE_LUT_ROOT, "CutFlow")
INSTALLED_CUTFLOW_SYSTEM_LUT_DIR = os.path.join(RESOLVE_LUT_ROOT, "CutFlow_System")
INSTALLED_CUTFLOW_DYNAMIC_LUT_DIR = os.path.join(RESOLVE_LUT_ROOT, "CutFlow_Dynamic")
INSTALLED_CUTFLOW_COPY_DIR = os.path.join(RESOLVE_LUT_ROOT, "CutFlow_CopyPresets")
INSTALLED_CUTFLOW_DCTL_DIR = os.path.join(RESOLVE_LUT_ROOT, "CutFlow_DCTL")

# Beginner-friendly Output Templates mapped to native ResolveFX CST_OUT color spaces
MASTER_TEMPLATES = {
    "Video Standar (Rec.709)": {
        "id": "full_postprod",
        "file": "CutFlow_01_Video_Rec709.drx",
        "out_cs": "REC709_COLORSPACE",
        "out_gamma": "TWOPOINTFOUR_GAMMA",
        "out_fwd_ootf": 1,
        "out_lut": "CST_Out_DWG_to_Rec709.cube",
        "fx_defaults": {"nr_on": False, "halation_on": False, "glow_on": False},
        "desc": "Output standar video YouTube, film, & sosial media (Rec.709 Gamma 2.4).",
    },
    "Photo Album (Foto sRGB)": {
        "id": "photo_album_srgb",
        "file": "CutFlow_02_Photo_sRGB.drx",
        "out_cs": "SRGB_COLORSPACE",
        "out_gamma": "SRGB_GAMMA",
        "out_fwd_ootf": 1,
        "out_lut": "CST_Out_DWG_to_sRGB.cube",
        "fx_defaults": {"nr_on": False, "halation_on": False, "glow_on": False},
        "desc": "Khusus foto & Photo Album: warna sRGB akurat untuk HP, web, dan cetak.",
    },
    "Film Analog (Halation + Glow)": {
        "id": "analog_film",
        "file": "CutFlow_03_Analog_Film.drx",
        "out_cs": "REC709_COLORSPACE",
        "out_gamma": "TWOPOINTFOUR_GAMMA",
        "out_fwd_ootf": 1,
        "out_lut": "CST_Out_DWG_to_Rec709.cube",
        "fx_defaults": {"nr_on": False, "halation_on": True, "glow_on": True},
        "desc": "Otomatis menyalakan efek Halation (Node 07) & Soft Glow (Node 08).",
    },
}

# Beginner-friendly Camera Input Profiles mapped to Resolve 21 official ColorSpaceTransformV2 FuIDs
CAMERA_INPUT_PROFILES = {
    "Standar / Non-LOG (Rec.709)": {
        "in_cs": "REC709_COLORSPACE",
        "in_gamma": "REC709_GAMMA",
        "in_inv_ootf": 1,
        "in_lut": "CST_In_Rec709_to_DWG.cube",
    },
    "Foto Kamera / HP (sRGB)": {
        "in_cs": "SRGB_COLORSPACE",
        "in_gamma": "SRGB_GAMMA",
        "in_inv_ootf": 1,
        "in_lut": "CST_In_Rec709_to_DWG.cube",
    },
    "Sony (S-Log3 / S-Gamut3.Cine)": {
        "in_cs": "SGAMUT3CINE_COLORSPACE",
        "in_gamma": "SONY_SLOG3_GAMMA",
        "in_inv_ootf": 0,
        "in_lut": "CST_In_SLog3_to_DWG.cube",
    },
    "Canon (C-Log3 / Cinema)": {
        "in_cs": "CANONLOG3_COLORSPACE",
        "in_gamma": "CANONLOG3_GAMMA",
        "in_inv_ootf": 0,
        "in_lut": "CST_In_CLog2_to_DWG.cube",
    },
    "Canon (C-Log2)": {
        "in_cs": "CANONLOG2_COLORSPACE",
        "in_gamma": "CANONLOG2_GAMMA",
        "in_inv_ootf": 0,
        "in_lut": "CST_In_CLog2_to_DWG.cube",
    },
    "Panasonic Lumix (V-Log)": {
        "in_cs": "VLOG_COLORSPACE",
        "in_gamma": "PANASONIC_VLOG_GAMMA",
        "in_inv_ootf": 0,
        "in_lut": "CST_In_VLog_to_DWG.cube",
    },
    "Fujifilm (F-Log2)": {
        "in_cs": "REC2020_COLORSPACE",
        "in_gamma": "FLOG2_OETF_GAMMA",
        "in_inv_ootf": 0,
        "in_lut": "CST_In_FLog2_to_DWG.cube",
    },
    "DJI Drone / Osmo (D-Log)": {
        "in_cs": "DGAMUT_COLORSPACE",
        "in_gamma": "DJI_DLOG_GAMMA",
        "in_inv_ootf": 0,
        "in_lut": "CST_In_DLog_to_DWG.cube",
    },
    "Apple iPhone (Apple Log)": {
        "in_cs": "APPLE_WG_COLORSPACE",
        "in_gamma": "APPLE_LOG_GAMMA",
        "in_inv_ootf": 0,
        "in_lut": "CST_In_SLog3_to_DWG.cube",
    },
    "Blackmagic (BMD Film Gen 5)": {
        "in_cs": "BMDVIDEOV5_COLORSPACE",
        "in_gamma": "BMDFILMV5_GAMMA",
        "in_inv_ootf": 0,
        "in_lut": "CST_In_BMDGen5_to_DWG.cube",
    },
}


def resolve_template_info(template_label_or_id):
    """Lookup template dict by current label, legacy ID, or keyword."""
    if template_label_or_id in MASTER_TEMPLATES:
        return MASTER_TEMPLATES[template_label_or_id]
    low = str(template_label_or_id or "").lower()
    if "photo" in low or "srgb" in low or low.startswith("02"):
        return MASTER_TEMPLATES["Photo Album (Foto sRGB)"]
    if "analog" in low or "film" in low or "halation" in low or low.startswith("04"):
        return MASTER_TEMPLATES["Film Analog (Halation + Glow)"]
    for info in MASTER_TEMPLATES.values():
        if info["id"] == template_label_or_id:
            return info
    return MASTER_TEMPLATES["Video Standar (Rec.709)"]


def resolve_camera_info(camera_label):
    """Lookup camera input profile with fallback for legacy v1.1/v1.2 label strings."""
    if camera_label in CAMERA_INPUT_PROFILES:
        return CAMERA_INPUT_PROFILES[camera_label]
    low = str(camera_label or "").lower()
    keyword_map = (
        ("s-log3", "Sony (S-Log3 / S-Gamut3.Cine)"),
        ("sony", "Sony (S-Log3 / S-Gamut3.Cine)"),
        ("c-log3", "Canon (C-Log3 / Cinema)"),
        ("c-log2", "Canon (C-Log2)"),
        ("canon", "Canon (C-Log3 / Cinema)"),
        ("v-log", "Panasonic Lumix (V-Log)"),
        ("panasonic", "Panasonic Lumix (V-Log)"),
        ("lumix", "Panasonic Lumix (V-Log)"),
        ("f-log", "Fujifilm (F-Log2)"),
        ("fuji", "Fujifilm (F-Log2)"),
        ("d-log", "DJI Drone / Osmo (D-Log)"),
        ("dji", "DJI Drone / Osmo (D-Log)"),
        ("apple", "Apple iPhone (Apple Log)"),
        ("iphone", "Apple iPhone (Apple Log)"),
        ("blackmagic", "Blackmagic (BMD Film Gen 5)"),
        ("bmd", "Blackmagic (BMD Film Gen 5)"),
        ("foto", "Foto Kamera / HP (sRGB)"),
    )
    for token, target_key in keyword_map:
        if token in low:
            return CAMERA_INPUT_PROFILES[target_key]
    return CAMERA_INPUT_PROFILES["Standar / Non-LOG (Rec.709)"]


def resolve_camera_label(camera_label):
    """Return canonical current dropdown label for any current or legacy camera profile string."""
    if camera_label in CAMERA_INPUT_PROFILES:
        return camera_label
    info = resolve_camera_info(camera_label)
    for lbl, val in CAMERA_INPUT_PROFILES.items():
        if val is info:
            return lbl
    return "Standar / Non-LOG (Rec.709)"


def resolve_template_label(template_label_or_id):
    """Return canonical current dropdown label for any current or legacy template string/id."""
    if template_label_or_id in MASTER_TEMPLATES:
        return template_label_or_id
    info = resolve_template_info(template_label_or_id)
    for lbl, val in MASTER_TEMPLATES.items():
        if val is info:
            return lbl
    return "Video Standar (Rec.709)"


def ensure_runtime_dirs():
    """Ensure user-writable runtime directories exist."""
    for folder in (
        USER_WORK_DIR,
        MASTER_TEMPLATES_DIR,
        PRESETS_DIR,
        STATE_CACHE_DIR,
        TEMP_DIR,
        USER_CUSTOM_LUTS_DIR,
    ):
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError:
            pass
