# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.2.0 - Constants, 12-Node Atomic Indices & DaVinci Standard Scales
"""

import os
import platform

PLUGIN_NAME = "CutFlow Studio"
PLUGIN_VERSION = "1.2.0"
METADATA_STATE_KEY = "CutFlow_State_v1"

# ==============================================================================
# 12-NODE ATOMIC PIPELINE INDICES (1-BASED, ALIGNED WITH SPEC.MD)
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

NODE_LABELS = {
    NODE_CST_IN: "01 CST_IN",
    NODE_NR: "02 NR",
    NODE_WB: "03 WB",
    NODE_EXPOSURE: "04 EXPOSURE",
    NODE_CONTRAST: "05 CONTRAST",
    NODE_SATURATION: "06 SATURATION",
    NODE_HALATION: "07 HALATION",
    NODE_GLOW: "08 GLOW",
    NODE_HSL: "09 HSL",
    NODE_TONE: "10 TONE",
    NODE_CST_OUT: "11 CST_OUT",
    NODE_LUT: "12 CREATIVE_LUT",
}

HSL_CHANNELS = (
    ("red", "Red (Merah)"),
    ("orange", "Orange (Kulit)"),
    ("yellow", "Yellow (Kuning)"),
    ("green", "Green (Hijau)"),
    ("aqua", "Aqua (Toska)"),
    ("blue", "Blue (Biru)"),
    ("purple", "Purple (Ungu)"),
    ("magenta", "Magenta"),
)

SYNC_TARGET_MODES = (
    ("photo_album", "Photo Album"),
    ("video_timeline", "Video Timeline"),
    ("both", "Album + Timeline"),
)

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
        "camera_profile": "Rec.709 / sRGB (Non-LOG)",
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


# ==============================================================================
# DIRECTORY & SYSTEM PATH RESOLUTION
# ==============================================================================
import tempfile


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

# Master Node Templates (.drx) with compact labels so dropdowns fit narrow plugin windows
MASTER_TEMPLATES = {
    "01 Video Master (DWG -> Rec.709)": {
        "id": "full_postprod",
        "file": "01_Full_12Node_PostProd.drx",
        "out_lut": "CST_Out_DWG_to_Rec709.cube",
        "fx_defaults": {"nr_on": False, "halation_on": True, "glow_on": False},
        "desc": "12-Node DWG ke Rec.709 2.4. Halation aktif, NR & Glow standby.",
    },
    "02 Photo Album (DWG -> sRGB 2.2)": {
        "id": "photo_album_srgb",
        "file": "02_Photo_Album_sRGB.drx",
        "out_lut": "CST_Out_DWG_to_sRGB.cube",
        "fx_defaults": {"nr_on": False, "halation_on": False, "glow_on": False},
        "desc": "Khusus Photo Album: output sRGB Gamma 2.2 untuk foto web, HP, dan cetak.",
    },
    "03 Social & Reels (60fps Ringan)": {
        "id": "fast_social_60fps",
        "file": "03_Fast_Social_60fps.drx",
        "out_lut": "CST_Out_DWG_to_Rec709.cube",
        "fx_defaults": {"nr_on": False, "halation_on": False, "glow_on": False},
        "desc": "Semua efek berat (NR, Halation, Glow) nonaktif agar playback ringan.",
    },
    "04 Analog Film (Halation + Glow)": {
        "id": "analog_film",
        "file": "04_Analog_Film_HalationGlow.drx",
        "out_lut": "CST_Out_DWG_to_Rec709.cube",
        "fx_defaults": {"nr_on": False, "halation_on": True, "glow_on": True},
        "desc": "Halation (N07) dan Soft Glow (N08) aktif untuk tekstur film analog.",
    },
    "05 Direct Rec.709 (Drone / Digicam)": {
        "id": "rec709_direct",
        "file": "05_Rec709_Direct.drx",
        "out_lut": "CST_Out_DWG_to_Rec709.cube",
        "fx_defaults": {"nr_on": False, "halation_on": False, "glow_on": False},
        "desc": "Media non-LOG dikonversi ke DWG di N01 agar highlight tetap aman.",
    },
}

# Camera Input Profiles mapped to pre-baked System CST_IN LUTs
CAMERA_INPUT_PROFILES = {
    "Rec.709 / sRGB (Non-LOG)": {
        "in_lut": "CST_In_Rec709_to_DWG.cube",
        "drx_override": "",
    },
    "Sony S-Log3 / S-Gamut3.Cine": {
        "in_lut": "CST_In_SLog3_to_DWG.cube",
        "drx_override": "Master_Sony_SLog3.drx",
    },
    "Panasonic V-Log / V-Gamut": {
        "in_lut": "CST_In_VLog_to_DWG.cube",
        "drx_override": "Master_Panasonic_VLog.drx",
    },
    "Canon C-Log2 / Cinema Gamut": {
        "in_lut": "CST_In_CLog2_to_DWG.cube",
        "drx_override": "Master_Canon_CLog2.drx",
    },
    "Fujifilm F-Log2 / F-Gamut": {
        "in_lut": "CST_In_FLog2_to_DWG.cube",
        "drx_override": "Master_Fuji_FLog2.drx",
    },
    "DJI D-Log / D-Gamut": {
        "in_lut": "CST_In_DLog_to_DWG.cube",
        "drx_override": "Master_DJI_DLog.drx",
    },
    "Blackmagic Film Gen 5": {
        "in_lut": "CST_In_BMDGen5_to_DWG.cube",
        "drx_override": "Master_BMD_Gen5.drx",
    },
    "Pass-Through (OFX CST Manual)": {
        "in_lut": "",
        "drx_override": "",
    },
}


def resolve_template_info(template_label_or_id):
    """Lookup template dict by current label, legacy v1.1 label prefix ('01'..'05'), or id."""
    if template_label_or_id in MASTER_TEMPLATES:
        return MASTER_TEMPLATES[template_label_or_id]
    prefix = str(template_label_or_id or "")[:2]
    for lbl, info in MASTER_TEMPLATES.items():
        if info["id"] == template_label_or_id or (prefix.isdigit() and lbl.startswith(prefix)):
            return info
    return next(iter(MASTER_TEMPLATES.values()))


def resolve_camera_info(camera_label):
    """Lookup camera input profile with fallback for legacy v1.1 label strings."""
    if camera_label in CAMERA_INPUT_PROFILES:
        return CAMERA_INPUT_PROFILES[camera_label]
    low = str(camera_label or "").lower()
    for lbl, info in CAMERA_INPUT_PROFILES.items():
        key_token = lbl.split("/")[0].split("(")[0].strip().lower()
        if key_token and key_token in low:
            return info
    return next(iter(CAMERA_INPUT_PROFILES.values()))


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
