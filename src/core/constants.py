# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.4.0 - Constants, Multi-Template PowerGrade Topologies, Camera CST Profiles & DaVinci Scales
Upgrades in v1.4.0 (Plan B + PowerGrade CutFlow + English Teal UI):
- 4 Selectable Node Grade Templates (Beginner 8-Node Simple Grade, Balanced 12-Node Standard Grade,
  Intermediate 14-Node Masking Grade with Compound Masking Node, and Pro 20-Node Effect PowerGrade
  with Dual Parallel Mixers & Compound Nodes matching the FigJam PowerGrade CutFlow specification).
- Full English UI & Diagnostics strings, Teal (#00dbc2) accent token, and 36-Category / 244-LUT catalog mapping.
"""

import os
import re
import platform
import tempfile

PLUGIN_NAME = "CutFlow Studio"
PLUGIN_VERSION = "1.4.0"
METADATA_STATE_KEY = "CutFlow_State_v1"
TEAL_ACCENT_HEX = "#00dbc2"

# ==============================================================================
# DEFAULT 12-NODE ATOMIC PIPELINE INDICES (1-BASED, STANDARD TEMPLATE)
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
    NODE_CST_IN: "CST IN",
    NODE_NR: "DENOISE",
    NODE_WB: "WHITE BALANCE",
    NODE_EXPOSURE: "EXPOSURE",
    NODE_CONTRAST: "CONTRAST",
    NODE_SATURATION: "SATURATION",
    NODE_HALATION: "HALATION",
    NODE_GLOW: "GLOW",
    NODE_HSL: "HSL",
    NODE_TONE: "SHADOW / TONE",
    NODE_CST_OUT: "CST OUT",
    NODE_LUT: "LUT",
}

NODE_PARAM_HINTS = {
    "cst_in": "Camera -> DaVinci Wide Gamut / Intermediate",
    "nr": "Spatial Noise Reduction (Luma & Chroma)",
    "wb": "White Balance (Temp & Tint)",
    "exposure": "Exposure & Offset",
    "contrast": "Contrast & 0.336 Pivot",
    "saturation": "Color Saturation",
    "tone": "Highlights, Shadows, Whites, Blacks & Vibrance",
    "hsl": "8-Channel Color Mixer + Skin Protection",
    "color_corr": "Secondary Color Correction / Curves",
    "masking": "Compound Masking Node (PowerWindows)",
    "halation": "ResolveFX Film Halation",
    "glow": "ResolveFX Soft Glow",
    "custom_fx": "Open Custom Effect Slot",
    "vignette": "ResolveFX Optical Vignette",
    "blur": "ResolveFX Lens / Gaussian Blur",
    "radial_blur": "ResolveFX Radial Blur",
    "mixer": "Parallel Node Mixer",
    "cst_out": "DaVinci Wide Gamut -> Rec.709 / Photo sRGB",
    "lut": "Creative 3D LUT Slot (.cube)",
}

# ==============================================================================
# 4 MULTI-LEVEL NODE GRADE TEMPLATES (BEGINNER -> PRO POWERGRADE)
# ==============================================================================
NODE_GRADE_TEMPLATES = {
    "Simple Grade (8 Nodes - Beginner)": {
        "id": "simple_8",
        "file": "CutFlow_Grade_01_Simple_8Nodes.drx",
        "num_nodes": 8,
        "desc": "Clean 8-node essential layout: CST In -> WB -> Exposure -> Contrast -> Saturation -> Shadow/Tone -> CST Out -> LUT.",
        "roles": {
            "cst_in": 1,
            "wb": 2,
            "exposure": 3,
            "contrast": 4,
            "saturation": 5,
            "tone": 6,
            "cst_out": 7,
            "lut": 8,
        },
        "labels": {
            1: "CST IN",
            2: "WHITE BALANCE",
            3: "EXPOSURE",
            4: "CONTRAST",
            5: "SATURATION",
            6: "SHADOW",
            7: "CST OUT",
            8: "LUT",
        },
        "heavy_fx": (),
    },
    "Standard Grade (12 Nodes - Balanced)": {
        "id": "standard_12",
        "file": "CutFlow_Grade_02_Standard_12Nodes.drx",
        "num_nodes": 12,
        "desc": "Balanced 12-node DWG pipeline with Denoise, Primary Controls, Halation, Glow, 8-Color HSL, Tone, CST Out & LUT.",
        "roles": {
            "cst_in": 1,
            "nr": 2,
            "wb": 3,
            "exposure": 4,
            "contrast": 5,
            "saturation": 6,
            "halation": 7,
            "glow": 8,
            "hsl": 9,
            "tone": 10,
            "cst_out": 11,
            "lut": 12,
        },
        "labels": dict(NODE_LABELS),
        "heavy_fx": (2, 7, 8),
    },
    "Masking Grade (14 Nodes - Intermediate)": {
        "id": "masking_14",
        "file": "CutFlow_Grade_03_Masking_14Nodes.drx",
        "num_nodes": 14,
        "desc": "14-node layout with Denoise, Primaries, Shadow, HSL, Color Correction, Vignette, Compound Masking, Blur, CST Out & LUT.",
        "roles": {
            "nr": 1,
            "cst_in": 2,
            "wb": 3,
            "exposure": 4,
            "contrast": 5,
            "saturation": 6,
            "tone": 7,
            "hsl": 8,
            "color_corr": 9,
            "vignette": 10,
            "masking": 11,
            "blur": 12,
            "cst_out": 13,
            "lut": 14,
        },
        "labels": {
            1: "DENOISE",
            2: "CST IN",
            3: "WHITE BALANCE",
            4: "EXPOSURE",
            5: "CONTRAST",
            6: "SATURATION",
            7: "SHADOW",
            8: "HSL",
            9: "COLOR CORR",
            10: "VIGNETTE",
            11: "MASKING",
            12: "BLUR",
            13: "CST OUT",
            14: "LUT",
        },
        "heavy_fx": (1, 10, 12),
    },
    "Effect PowerGrade (20 Nodes - Pro Parallel)": {
        "id": "effect_pro_20",
        "file": "CutFlow_Grade_04_PowerGrade_20Nodes.drx",
        "num_nodes": 20,
        "desc": "Full CutFlow PowerGrade: Denoise -> CST In -> Primaries -> Shadow -> HSL -> Color Corr -> Compound Masking -> Parallel FX Mixer (Halation/Glow/FX) -> Parallel Optics Mixer (Vignette/Radial Blur/Lens Blur) -> CST Out -> Compound LUT.",
        "roles": {
            "nr": 1,
            "cst_in": 2,
            "wb": 3,
            "exposure": 4,
            "contrast": 5,
            "saturation": 6,
            "tone": 7,
            "hsl": 8,
            "color_corr": 9,
            "masking": 10,
            "halation": 11,
            "glow": 12,
            "custom_fx": 13,
            "fx_mixer_1": 14,
            "vignette": 15,
            "radial_blur": 16,
            "blur": 17,
            "fx_mixer_2": 18,
            "cst_out": 19,
            "lut": 20,
        },
        "labels": {
            1: "DENOISE",
            2: "CST IN",
            3: "WHITE BALANCE",
            4: "EXPOSURE",
            5: "CONTRAST",
            6: "SATURATION",
            7: "SHADOW",
            8: "HSL",
            9: "COLOR CORR",
            10: "MASKING",
            11: "HALATION",
            12: "GLOW",
            13: "ANY EFFECT",
            14: "",
            15: "VIGNETTE",
            16: "RADIAL BLUR",
            17: "LENS BLUR",
            18: "",
            19: "CST OUT",
            20: "LUT",
        },
        "heavy_fx": (1, 11, 12, 15, 16, 17),
    },
}

DEFAULT_NODE_TEMPLATE_LABEL = "Standard Grade (12 Nodes - Balanced)"

HSL_CHANNELS = (
    ("red", "Red"),
    ("orange", "Skin / Orange"),
    ("yellow", "Yellow"),
    ("green", "Green"),
    ("aqua", "Aqua / Teal"),
    ("blue", "Blue"),
    ("purple", "Purple"),
    ("magenta", "Magenta"),
)

CATEGORY_FRIENDLY_NAMES = {
    "01_Dark_Aesthetic": "Dark Aesthetic",
    "01_Essential_V2": "Essential V2 (Dark)",
    "01_Kodachrome_64": "Kodachrome 64",
    "02_Dazzcam_Inspired": "Dazzcam Inspired",
    "02_Palm_Springs": "Palm Springs",
    "03_Fuji_Film_Inspired": "Fuji Film Classic",
    "03_Portra_400": "Kodak Portra 400",
    "04_Digicam": "Digicam Y2K",
    "04_Portra_800": "Kodak Portra 800",
    "05_Fashion_Film": "Fashion Editorial",
    "05_Moody_Grain": "Moody Grain",
    "06_Cozy_Cafe": "Cozy Cafe",
    "06_Nomad": "Nomad Adventure",
    "07_Filmmaker": "Filmmaker Cinema",
    "07_Retro": "Retro Analog",
    "08_Portrait_160": "Kodak Portra 160",
    "08_Vintage": "Vintage Film",
    "09_Portrait_Preset": "Portrait Preset",
    "09_Road_Runner": "Road Runner",
    "10_Landscape": "Landscape Nature",
    "10_Moody_Aqua": "Moody Aqua",
    "11_Lomography": "Lomography",
    "11_Travel": "Travel Journal",
    "12_Cinematic_Viral": "Cinematic Viral",
    "12_Kodak_Portra_Standard": "Portra Standard",
    "13_Elite_Chrome": "Elite Chrome",
    "13_LanceaLUT": "Lancea Signature (35)",
    "13_ThreadLUT": "Thread LUT",
    "14_Brooklyn": "Brooklyn Street",
    "15_Hollywood": "Hollywood Blockbuster",
    "16_Creatives": "Creative Moods",
    "17_Vintage_Fox": "Vintage Fox",
    "18_Fast_Film": "Fast Film",
    "19_Dusk": "Dusk & Blue Hour",
    "20_Portrait": "Studio Portrait",
    "21_Lightroom_Aesthetic": "Lightroom Aesthetic",
    "22_Essential": "Essential Minimal",
    "23_Fujifilm_Simulations": "Fujifilm Simulations",
    "99_Custom_CutFlow": "My Custom LUTs",
    "14_Custom_CutFlow": "My Custom LUTs",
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
    # Shadow / Tone Node Controls
    "highlights": {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 0.5,   "fmt": "{:+.1f}"},
    "shadows":    {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 0.5,   "fmt": "{:+.1f}"},
    "whites":     {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 0.5,   "fmt": "{:+.1f}"},
    "blacks":     {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 0.5,   "fmt": "{:+.1f}"},
    "vibrance":   {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 0.5,   "fmt": "{:+.1f}"},
    # 8-Channel HSL Controls (-100..+100)
    "hsl_hue":    {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 1.0,   "fmt": "{:+.0f}"},
    "hsl_sat":    {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 1.0,   "fmt": "{:+.0f}"},
    "hsl_lum":    {"min": -100.0,  "max": 100.0,  "default": 0.0,   "step": 1.0,   "fmt": "{:+.0f}"},
    "skin_prot":  {"min": 0.0,     "max": 100.0,  "default": 50.0,  "step": 1.0,   "fmt": "{:.0f}"},
}


def make_default_hsl_dict():
    return {ch_key: {"h": 0.0, "s": 0.0, "l": 0.0} for ch_key, _ in HSL_CHANNELS}


def make_default_clip_state():
    """Return a clean DaVinci-standard default state dictionary for a clip or photo."""
    return {
        "version": PLUGIN_VERSION,
        "node_template_id": "standard_12",
        "template_id": "full_postprod",
        "camera_profile": "Standard / Non-LOG (Rec.709)",
        "cst_ofx_ready": False,
        # Primary Atomic Nodes
        "temp": 0.0,
        "tint": 0.0,
        "exposure": 0.00,
        "offset": 0.000,
        "contrast": 1.000,
        "pivot": 0.336,
        "saturation": 50.00,
        # Shadow / Tone Controls
        "highlights": 0.0,
        "shadows": 0.0,
        "whites": 0.0,
        "blacks": 0.0,
        "vibrance": 0.0,
        # 8-Channel HSL Controls
        "hsl": make_default_hsl_dict(),
        "skin_prot": 50.0,
        # Node Enable / Bypass States
        "nr_on": False,
        "halation_on": False,
        "glow_on": False,
        "vignette_on": False,
        "blur_on": False,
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
        # Active Creative LUT tracking
        "lut_category": "",
        "lut_rel_path": "",
    }


def format_cutflow_lut_filename(raw_name):
    """Standardize user-saved or residual LUT names into `CutFlow_xxxxxx.cube`."""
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

# Output Color Space Templates mapped to native ResolveFX CST_OUT color spaces
MASTER_TEMPLATES = {
    "Standard Video (Rec.709)": {
        "id": "full_postprod",
        "file": "CutFlow_01_Video_Rec709.drx",
        "out_cs": "REC709_COLORSPACE",
        "out_gamma": "TWOPOINTFOUR_GAMMA",
        "out_fwd_ootf": 1,
        "out_lut": "CST_Out_DWG_to_Rec709.cube",
        "fx_defaults": {"nr_on": False, "halation_on": False, "glow_on": False},
        "desc": "Standard video output for YouTube, film & social media (Rec.709 Gamma 2.4).",
    },
    "Photo Album / Web (sRGB)": {
        "id": "photo_album_srgb",
        "file": "CutFlow_02_Photo_sRGB.drx",
        "out_cs": "SRGB_COLORSPACE",
        "out_gamma": "SRGB_GAMMA",
        "out_fwd_ootf": 1,
        "out_lut": "CST_Out_DWG_to_sRGB.cube",
        "fx_defaults": {"nr_on": False, "halation_on": False, "glow_on": False},
        "desc": "Dedicated Photo Album & still photo output (sRGB Gamma 2.2 for mobile, web & print).",
    },
    "Analog Film (Halation + Glow)": {
        "id": "analog_film",
        "file": "CutFlow_03_Analog_Film.drx",
        "out_cs": "REC709_COLORSPACE",
        "out_gamma": "TWOPOINTFOUR_GAMMA",
        "out_fwd_ootf": 1,
        "out_lut": "CST_Out_DWG_to_Rec709.cube",
        "fx_defaults": {"nr_on": False, "halation_on": True, "glow_on": True},
        "desc": "Rec.709 output with Film Halation & Soft Glow enabled automatically.",
    },
}

# Camera Input Profiles mapped to Resolve 21 official ColorSpaceTransformV2 FuIDs
CAMERA_INPUT_PROFILES = {
    "Standard / Non-LOG (Rec.709)": {
        "in_cs": "REC709_COLORSPACE",
        "in_gamma": "REC709_GAMMA",
        "in_inv_ootf": 1,
        "in_lut": "CST_In_Rec709_to_DWG.cube",
    },
    "Camera / Phone Photo (sRGB)": {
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


def resolve_node_template_info(label_or_id):
    """Lookup one of the 4 Node Grade Templates by dropdown label, ID, or node count."""
    if label_or_id in NODE_GRADE_TEMPLATES:
        return NODE_GRADE_TEMPLATES[label_or_id]
    low = str(label_or_id or "").lower()
    for info in NODE_GRADE_TEMPLATES.values():
        if info["id"] == low:
            return info
    if "simple" in low or "8" in low or "beginner" in low:
        return NODE_GRADE_TEMPLATES["Simple Grade (8 Nodes - Beginner)"]
    if "mask" in low or "14" in low or "intermediate" in low:
        return NODE_GRADE_TEMPLATES["Masking Grade (14 Nodes - Intermediate)"]
    if "effect" in low or "power" in low or "20" in low or "parallel" in low or "pro" in low:
        return NODE_GRADE_TEMPLATES["Effect PowerGrade (20 Nodes - Pro Parallel)"]
    return NODE_GRADE_TEMPLATES[DEFAULT_NODE_TEMPLATE_LABEL]


def resolve_node_template_label(label_or_id):
    if label_or_id in NODE_GRADE_TEMPLATES:
        return label_or_id
    info = resolve_node_template_info(label_or_id)
    for lbl, val in NODE_GRADE_TEMPLATES.items():
        if val is info:
            return lbl
    return DEFAULT_NODE_TEMPLATE_LABEL


def detect_node_template_id_by_count(num_nodes):
    """Infer the closest CutFlow Node Grade Template ID from a clip's live node count."""
    n = int(num_nodes or 0)
    if n >= 18:
        return "effect_pro_20"
    if n >= 14:
        return "masking_14"
    if n == 8:
        return "simple_8"
    return "standard_12"


def resolve_template_info(template_label_or_id):
    """Lookup output CST template dict by current English label, legacy Indonesian label, or ID."""
    if template_label_or_id in MASTER_TEMPLATES:
        return MASTER_TEMPLATES[template_label_or_id]
    low = str(template_label_or_id or "").lower()
    if "photo" in low or "foto" in low or "srgb" in low or low.startswith("02"):
        return MASTER_TEMPLATES["Photo Album / Web (sRGB)"]
    if "analog" in low or "film" in low or "halation" in low or low.startswith("04"):
        return MASTER_TEMPLATES["Analog Film (Halation + Glow)"]
    for info in MASTER_TEMPLATES.values():
        if info["id"] == template_label_or_id:
            return info
    return MASTER_TEMPLATES["Standard Video (Rec.709)"]


def resolve_camera_info(camera_label):
    """Lookup camera input profile with backward compatibility for legacy Indonesian/v1.x labels."""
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
        ("photo", "Camera / Phone Photo (sRGB)"),
        ("foto", "Camera / Phone Photo (sRGB)"),
        ("srgb", "Camera / Phone Photo (sRGB)"),
    )
    for token, target_key in keyword_map:
        if token in low:
            return CAMERA_INPUT_PROFILES[target_key]
    return CAMERA_INPUT_PROFILES["Standard / Non-LOG (Rec.709)"]


def resolve_camera_label(camera_label):
    """Return canonical current English dropdown label for any current or legacy camera profile string."""
    if camera_label in CAMERA_INPUT_PROFILES:
        return camera_label
    info = resolve_camera_info(camera_label)
    for lbl, val in CAMERA_INPUT_PROFILES.items():
        if val is info:
            return lbl
    return "Standard / Non-LOG (Rec.709)"


def resolve_template_label(template_label_or_id):
    """Return canonical current English dropdown label for any current or legacy output template string/id."""
    if template_label_or_id in MASTER_TEMPLATES:
        return template_label_or_id
    info = resolve_template_info(template_label_or_id)
    for lbl, val in MASTER_TEMPLATES.items():
        if val is info:
            return lbl
    return "Standard Video (Rec.709)"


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
