#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
================================================================================
CutFlow Studio v1.4.0 - Multi-Template PowerGrades, Plan B Photo Album & 244 LUTs
Target Host : DaVinci Resolve 21 Studio (Color Page & Photo Page, Non-App Store)
Generated   : 2026-12-11 20:37:01
Repository  : https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve
================================================================================
"""


# ==============================================================================
# MODULE: src/core/constants.py
# ==============================================================================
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



# ==============================================================================
# MODULE: src/core/lut_catalog.py
# ==============================================================================
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.4.0 - Multi-Grid 36-Category / 244-LUT Catalog & Oklab Perceptual Matcher
Supports 16^3, 17^3, 32^3, 33^3, 64^3, and 65^3 .cube files across all 36 built-in CutFlow
LUT categories (Lancea_*.cube) as well as user-saved CutFlow_xxxxxx.cube custom LUTs.
"""

import os
import re
import json

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False
# [Bundled internal import omitted]


def _repo_fallback_lut_dir():
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        repo_root = os.path.dirname(os.path.dirname(here))
        return os.path.join(repo_root, "LUT CutFlow")
    except Exception:
        return ""


def _rgb_patches_to_oklab(rgb_arr):
    """Convert (..., 3) sRGB array in [0..1] to CIE Oklab for perceptual LUT comparison."""
    srgb = np.clip(rgb_arr, 0.0, 1.0)
    lin = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    r, g, b = lin[..., 0], lin[..., 1], lin[..., 2]

    l_lms = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m_lms = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s_lms = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b

    l_ = np.cbrt(np.maximum(l_lms, 0.0))
    m_ = np.cbrt(np.maximum(m_lms, 0.0))
    s_ = np.cbrt(np.maximum(s_lms, 0.0))

    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_o = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return np.stack([L, a, b_o], axis=-1)


def _make_compact_short_name(stem):
    """Create a concise human-readable label for compact UI buttons while preserving full stem in dropdowns."""
    s = re.sub(r"^(?:Lancea|CutFlow)[_\-\s]+", "", str(stem or ""), flags=re.IGNORECASE)
    s = re.sub(r"(?:[_\-\s]*Rec709)$", "", s, flags=re.IGNORECASE)
    s = s.replace("_", " ").strip()
    return s or str(stem or "LUT")


class LutCatalog:
    """Indexes all 36 categories / 244+ .cube LUTs and supports fast Oklab visual matching."""

    CUSTOM_CATEGORY_KEY = "99_Custom_CutFlow"

    def __init__(self, extra_roots=None):
        self.categories = {}
        self.category_labels = {}
        self.all_entries = []
        self.root_dir = self._detect_lut_root(extra_roots)
        self._fingerprint_cache_path = os.path.join(STATE_CACHE_DIR, "lut_fingerprints_v4.json")
        self._fingerprints = None
        self.refresh()

    @staticmethod
    def _count_readable_cubes(path):
        if not path or not os.path.isdir(path):
            return 0
        count = 0
        checked_read = False
        try:
            for cat_name in os.listdir(path):
                cat_dir = os.path.join(path, cat_name)
                if not os.path.isdir(cat_dir):
                    continue
                for fname in os.listdir(cat_dir):
                    if fname.lower().endswith(".cube"):
                        if not checked_read:
                            with open(os.path.join(cat_dir, fname), "r", encoding="utf-8", errors="ignore") as f:
                                f.read(64)
                            checked_read = True
                        count += 1
        except Exception:
            return 0
        return count

    def _detect_lut_root(self, extra_roots=None):
        candidates = []
        if extra_roots:
            candidates.extend(extra_roots)
        candidates.append(INSTALLED_CUTFLOW_LUT_DIR)
        candidates.append(os.path.join(USER_WORK_DIR, "CutFlow_LUTs"))
        repo_dir = _repo_fallback_lut_dir()
        if repo_dir:
            candidates.append(repo_dir)

        best_path = INSTALLED_CUTFLOW_LUT_DIR
        best_count = 0
        for path in candidates:
            cnt = self._count_readable_cubes(path)
            # If installed Resolve LUT directory already has the full v1.4.0 collection (>=200 LUTs), prefer it first
            if path == INSTALLED_CUTFLOW_LUT_DIR and cnt >= 200:
                return path
            if cnt > best_count:
                best_count = cnt
                best_path = path
        return best_path

    def refresh(self):
        self.categories = {}
        self.category_labels = {}
        self.all_entries = []
        if not self.root_dir or not os.path.isdir(self.root_dir):
            return

        for cat_name in sorted(os.listdir(self.root_dir)):
            cat_dir = os.path.join(self.root_dir, cat_name)
            if not os.path.isdir(cat_dir):
                continue

            friendly_cat = CATEGORY_FRIENDLY_NAMES.get(
                cat_name,
                cat_name.split("_", 1)[-1].replace("_", " ").strip() or cat_name,
            )

            items = []
            for fname in sorted(os.listdir(cat_dir)):
                if not fname.lower().endswith(".cube"):
                    continue
                abs_path = os.path.join(cat_dir, fname)
                rel_to_resolve = self._compute_resolve_relative_path(abs_path, cat_name, fname)
                stem = os.path.splitext(fname)[0]
                short_title = _make_compact_short_name(stem)
                entry = {
                    "category": cat_name,
                    "category_label": friendly_cat,
                    "filename": fname,
                    "cutflow_name": stem,
                    "display_name": stem,
                    "short_name": short_title,
                    "abs_path": abs_path,
                    "resolve_rel_path": rel_to_resolve,
                }
                items.append(entry)
                self.all_entries.append(entry)

            if items:
                self.categories[cat_name] = items
                self.category_labels[cat_name] = friendly_cat

        # Index user-saved CutFlow_xxxxxx.cube custom LUTs
        custom_items = []
        seen_custom = set()
        for custom_dir in (INSTALLED_CUTFLOW_COPY_DIR, USER_CUSTOM_LUTS_DIR):
            if not custom_dir or not os.path.isdir(custom_dir):
                continue
            for fname in sorted(os.listdir(custom_dir)):
                if not fname.lower().endswith(".cube") or fname.lower() in seen_custom:
                    continue
                seen_custom.add(fname.lower())
                abs_path = os.path.join(custom_dir, fname)
                norm_root = os.path.normcase(os.path.abspath(RESOLVE_LUT_ROOT))
                norm_abs = os.path.normcase(os.path.abspath(abs_path))
                if norm_abs.startswith(norm_root + os.sep):
                    rel_to_resolve = os.path.relpath(abs_path, RESOLVE_LUT_ROOT).replace("\\", "/")
                else:
                    rel_to_resolve = abs_path
                stem = os.path.splitext(fname)[0]
                short_title = _make_compact_short_name(stem)
                entry = {
                    "category": self.CUSTOM_CATEGORY_KEY,
                    "category_label": CATEGORY_FRIENDLY_NAMES.get(self.CUSTOM_CATEGORY_KEY, "My Custom LUTs"),
                    "filename": fname,
                    "cutflow_name": stem,
                    "display_name": stem,
                    "short_name": short_title,
                    "abs_path": abs_path,
                    "resolve_rel_path": rel_to_resolve,
                }
                custom_items.append(entry)
                self.all_entries.append(entry)
        if custom_items:
            self.categories[self.CUSTOM_CATEGORY_KEY] = custom_items
            self.category_labels[self.CUSTOM_CATEGORY_KEY] = CATEGORY_FRIENDLY_NAMES.get(
                self.CUSTOM_CATEGORY_KEY, "My Custom LUTs"
            )

    @staticmethod
    def _compute_resolve_relative_path(abs_path, cat_name, fname):
        norm_root = os.path.normcase(os.path.abspath(RESOLVE_LUT_ROOT))
        norm_abs = os.path.normcase(os.path.abspath(abs_path))
        if norm_abs.startswith(norm_root + os.sep):
            rel = os.path.relpath(abs_path, RESOLVE_LUT_ROOT)
            return rel.replace("\\", "/")
        return f"CutFlow/{cat_name}/{fname}"

    def get_category_names(self):
        return list(self.categories.keys())

    def get_category_label(self, category):
        return self.category_labels.get(category, category)

    def get_luts_in_category(self, category):
        return self.categories.get(category, [])

    def total_count(self):
        return len(self.all_entries)

    def find_by_resolve_lut_value(self, lut_val):
        """Match a string returned by Graph.GetLUT() back to a catalog item."""
        if not lut_val:
            return None
        norm_target = lut_val.replace("\\", "/").lower().strip()
        target_base = os.path.basename(norm_target)
        target_canonical = format_cutflow_lut_filename(target_base).lower()
        for item in self.all_entries:
            if item["resolve_rel_path"].replace("\\", "/").lower() == norm_target:
                return item
            if item["abs_path"].replace("\\", "/").lower() == norm_target:
                return item
            if item["filename"].lower() in (target_base, target_canonical):
                return item
        return None

    # --------------------------------------------------------------------------
    # Fast 64-Patch (4x4x4) Perceptual Oklab LUT Fingerprinting
    # --------------------------------------------------------------------------
    @staticmethod
    def parse_cube_sampled_patches(cube_path):
        size = None
        rows = []
        try:
            with open(cube_path, "r", encoding="utf-8", errors="ignore") as f:
                for raw_line in f:
                    line = raw_line.strip()
                    if not line or line.startswith("#"):
                        continue
                    upper = line.upper()
                    if upper.startswith("LUT_3D_SIZE"):
                        parts = line.split()
                        if len(parts) >= 2:
                            size = int(parts[1])
                        continue
                    if upper[0].isalpha():
                        continue
                    parts = line.split()
                    if len(parts) >= 3:
                        rows.append((float(parts[0]), float(parts[1]), float(parts[2])))
        except Exception:
            return None

        if not size or len(rows) < size * size * size:
            return None

        idxs = [0, max(0, round((size - 1) / 3.0)), min(size - 1, round(2.0 * (size - 1) / 3.0)), size - 1]
        patch = []
        for b_i in idxs:
            for g_i in idxs:
                for r_i in idxs:
                    flat_idx = r_i + size * (g_i + size * b_i)
                    rgb = rows[flat_idx]
                    patch.extend([round(rgb[0], 5), round(rgb[1], 5), round(rgb[2], 5)])
        return patch

    def ensure_fingerprints(self):
        if self._fingerprints is not None:
            return self._fingerprints

        cached = {}
        if os.path.exists(self._fingerprint_cache_path):
            try:
                with open(self._fingerprint_cache_path, "r", encoding="utf-8") as f:
                    cached = json.load(f)
            except Exception:
                cached = {}

        updated = False
        result = {}
        for item in self.all_entries:
            key = f"{item['category']}/{item['filename']}"
            if key in cached and len(cached[key]) == 192:
                result[key] = cached[key]
            else:
                fp = self.parse_cube_sampled_patches(item["abs_path"])
                if fp is not None:
                    result[key] = fp
                    updated = True

        if updated:
            try:
                os.makedirs(os.path.dirname(self._fingerprint_cache_path), exist_ok=True)
                with open(self._fingerprint_cache_path, "w", encoding="utf-8") as f:
                    json.dump(result, f)
            except Exception:
                pass

        self._fingerprints = result
        return result

    def match_top_k_luts(self, target_64_rgb, top_k=3):
        """Rank all 244+ built-in CutFlow LUTs by weighted CIE Oklab perceptual distance."""
        if not HAS_NUMPY or not self.all_entries:
            return []
        fps = self.ensure_fingerprints()
        target_rgb = np.asarray(target_64_rgb, dtype=np.float32).reshape(-1, 3)
        if target_rgb.shape[0] != 64:
            return []

        target_lab = _rgb_patches_to_oklab(target_rgb)
        p4 = np.array([0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0], dtype=np.float32)
        bg, gg, rg = np.meshgrid(p4, p4, p4, indexing="ij")
        grid_pts = np.stack([rg.ravel(), gg.ravel(), bg.ravel()], axis=-1)
        interior_w = 1.0 + 1.5 * np.exp(-np.sum((grid_pts - 0.45) ** 2, axis=-1) / 0.25)

        scored = []
        for item in self.all_entries:
            key = f"{item['category']}/{item['filename']}"
            vec = fps.get(key)
            if not vec:
                continue
            cand_rgb = np.asarray(vec, dtype=np.float32).reshape(64, 3)
            cand_lab = _rgb_patches_to_oklab(cand_rgb)
            dL = (cand_lab[:, 0] - target_lab[:, 0]) ** 2
            dab = (cand_lab[:, 1] - target_lab[:, 1]) ** 2 + (cand_lab[:, 2] - target_lab[:, 2]) ** 2
            dist = float(np.average(0.65 * dL + 1.85 * dab, weights=interior_w))
            scored.append((dist, item))

        scored.sort(key=lambda x: x[0])
        return [it for _, it in scored[:top_k]]



# ==============================================================================
# MODULE: src/color_engine/system_luts.py
# ==============================================================================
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



# ==============================================================================
# MODULE: src/color_engine/drx_builder.py
# ==============================================================================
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
# [Bundled internal import omitted]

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



# ==============================================================================
# MODULE: src/color_engine/copy_param_solver.py
# ==============================================================================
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
# [Bundled internal import omitted]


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



# ==============================================================================
# MODULE: src/core/photo_album_driver.py
# ==============================================================================
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.4.0 - Sequence Log Detector & Color Page Gallery Grade Driver (Plan B Edition)

Key Capabilities:
1. `detect_active_sequence_from_resolve_log()`:
   Reads the tail of DaVinci Resolve's `davinci_resolve.log` (`Current sequence (<Name>) is changed`)
   to distinguish an active manually-created `Photo Album` (`Sm2MpPhotoAlbumClip`) from a `Timeline`
   (`Sm2Timeline`) with 100% accuracy — solving Resolve 21.0.4's `project.GetCurrentTimeline()`
   limitation where `GetCurrentTimeline()` returns `None` or a background `Sm2Timeline` while a
   Photo Album is open on screen.
2. `sync_cutflow_powergrades_to_gallery()`:
   Imports CutFlow's 4 Node Grade Templates (8, 12, 14, and 20-Node PowerGrade) into a dedicated
   Resolve Gallery album (`CutFlow PowerGrades`) so users can also apply them natively at any time.
3. `apply_drx_via_gallery_to_photo_album()`:
   Imports a full-state CutFlow `.drx` (with companion `.png` thumbnail, Node Labels, ResolveFX CST,
   baked Primary CDL, and baked `.cube` LUTs) into Gallery Still Album `CutFlow Live` via official
   `Project.GetGallery()` API and triggers `Apply Grade` on the Color Page using ONLY Qt 5.15
   supported UIA properties (`UIA_NamePropertyId = 30005`, `UIA_ControlTypePropertyId = 30003`,
   and bounding rectangles — ZERO `UIA_AutomationId`, ZERO `VK_ESCAPE`, ZERO off-screen window moves).
"""

import os
import re
import time
import ctypes
import platform
import subprocess


CUTFLOW_LIVE_ALBUM_NAME = "CutFlow Live"
CUTFLOW_LIVE_STILL_LABEL = "CutFlow_Live_Grade"
CUTFLOW_POWERGRADE_ALBUM_NAME = "CutFlow PowerGrades"

_LOG_CACHE = {
    "path": "",
    "mtime_ns": -1,
    "size": -1,
    "sequence_name": "",
    "project_name": "",
}

_CALIBRATED_STILL_OFFSET = {
    "hwnd": 0,
    "win_w": 0,
    "win_h": 0,
    "dx": 0,
    "dy": 0,
}

_SEQ_CHANGED_RE = re.compile(r"Current sequence \((.+?)\) is changed")
_PROJ_CHANGED_RE = re.compile(
    r"(?:Loading project|Project loaded|Current project|Switching to project)\s*\((.+?)\)",
    re.IGNORECASE,
)


# ==============================================================================
# 1. FAST READ-ONLY DAVINCI RESOLVE LOG SEQUENCE DETECTOR (< 0.3 ms)
# ==============================================================================
def get_resolve_log_path():
    system = platform.system()
    if system == "Windows":
        appdata = os.environ.get("APPDATA", os.path.expanduser(r"~\AppData\Roaming"))
        return os.path.join(
            appdata, "Blackmagic Design", "DaVinci Resolve", "Support", "logs", "davinci_resolve.log"
        )
    if system == "Darwin":
        return os.path.expanduser(
            "~/Library/Application Support/Blackmagic Design/DaVinci Resolve/logs/davinci_resolve.log"
        )
    return os.path.expanduser("~/.local/share/DaVinciResolve/logs/davinci_resolve.log")


def detect_active_sequence_from_resolve_log(expected_project_name=""):
    """
    Return the name of the most recently activated sequence (`Photo Album` or `Timeline`) from
    `davinci_resolve.log`, or `""` if unavailable. Cached by `(mtime_ns, size)`.
    """
    log_path = get_resolve_log_path()
    if not log_path or not os.path.isfile(log_path):
        return ""

    try:
        st = os.stat(log_path)
        mtime_ns = getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9))
        size = int(st.st_size)
    except OSError:
        return ""

    if (
        _LOG_CACHE["path"] == log_path
        and _LOG_CACHE["mtime_ns"] == mtime_ns
        and _LOG_CACHE["size"] == size
    ):
        cached_proj = _LOG_CACHE["project_name"]
        if not expected_project_name or not cached_proj or cached_proj == expected_project_name:
            return _LOG_CACHE["sequence_name"]

    tail_bytes = 98304  # 96 KB tail is < 0.3ms to read and covers hundreds of recent UI signals
    try:
        with open(log_path, "rb") as f:
            if size > tail_bytes:
                f.seek(size - tail_bytes)
            raw = f.read()
        text = raw.decode("utf-8", errors="ignore")
    except OSError:
        return ""

    # Restrict to the latest Resolve session block if a session header appears inside the tail
    session_marker = "==========[NEW LOG SESSION]"
    last_sess = text.rfind(session_marker)
    if last_sess >= 0:
        text = text[last_sess:]

    lines = text.splitlines()
    latest_seq = ""
    latest_proj = ""

    for line in reversed(lines):
        if not latest_seq and "Current sequence (" in line:
            m_seq = _SEQ_CHANGED_RE.search(line)
            if m_seq:
                latest_seq = m_seq.group(1).strip()
        if not latest_proj and ("project (" in line.lower()):
            m_proj = _PROJ_CHANGED_RE.search(line)
            if m_proj:
                latest_proj = m_proj.group(1).strip()
                # If a project load line occurred AFTER any sequence line, stop so we don't use an older project's sequence
                if not latest_seq:
                    break
        if latest_seq and latest_proj:
            break

    _LOG_CACHE["path"] = log_path
    _LOG_CACHE["mtime_ns"] = mtime_ns
    _LOG_CACHE["size"] = size
    _LOG_CACHE["sequence_name"] = latest_seq
    _LOG_CACHE["project_name"] = latest_proj

    if expected_project_name and latest_proj and latest_proj != expected_project_name:
        return ""
    return latest_seq


# ==============================================================================
# 2. GALLERY STILL & POWERGRADE ALBUM HELPERS (OFFICIAL PROJECT PYTHON API)
# ==============================================================================
def _find_or_create_still_album(gallery, target_name, prefer_powergrade=False):
    if not gallery:
        return None

    # Search existing albums first
    getter_names = (
        ("GetGalleryPowerGradeAlbums", "GetPowerGradeAlbums", "GetGalleryStillAlbums")
        if prefer_powergrade
        else ("GetGalleryStillAlbums",)
    )
    for g_fn in getter_names:
        if hasattr(gallery, g_fn):
            try:
                albums = getattr(gallery, g_fn)() or []
                for alb in albums:
                    try:
                        nm = (gallery.GetAlbumName(alb) or "").strip()
                        if nm == target_name:
                            return alb
                    except Exception:
                        pass
            except Exception:
                pass

    # Create new album if not found
    creator_names = (
        ("CreateGalleryPowerGradeAlbum", "CreateGalleryStillAlbum")
        if prefer_powergrade
        else ("CreateGalleryStillAlbum",)
    )
    for c_fn in creator_names:
        if hasattr(gallery, c_fn):
            try:
                alb = getattr(gallery, c_fn)()
                if alb:
                    try:
                        gallery.SetAlbumName(alb, target_name)
                    except Exception:
                        pass
                    return alb
            except Exception:
                pass
    return None


def stage_drx_in_cutflow_live_gallery(project, drx_path):
    """
    Import `drx_path` into Resolve Gallery Still Album `CutFlow Live` as Still #1
    labeled `CutFlow_Live_Grade`, and make `CutFlow Live` the active Gallery Still Album.
    """
    if not project or not drx_path or not os.path.isfile(drx_path):
        return False, "Gallery or .drx file unavailable."
    try:
        gallery = project.GetGallery()
    except Exception:
        gallery = None
    if not gallery:
        return False, "Could not access DaVinci Resolve Project Gallery."

    album = _find_or_create_still_album(gallery, CUTFLOW_LIVE_ALBUM_NAME, prefer_powergrade=False)
    if not album:
        # Fallback to current still album if Resolve declines creating a new still album
        try:
            album = gallery.GetCurrentStillAlbum()
        except Exception:
            album = None
    if not album:
        return False, "No writable Gallery Still Album found in current project."

    try:
        gallery.SetCurrentStillAlbum(album)
    except Exception:
        pass

    # Clean previous temporary CutFlow_Live_Grade stills so our imported grade is always Still #1!
    try:
        existing_stills = album.GetStills() or []
        to_delete = []
        album_name = ""
        try:
            album_name = (gallery.GetAlbumName(album) or "").strip()
        except Exception:
            pass
        if album_name == CUTFLOW_LIVE_ALBUM_NAME:
            to_delete = list(existing_stills)
        else:
            for st in existing_stills:
                try:
                    if (album.GetLabel(st) or "").strip() == CUTFLOW_LIVE_STILL_LABEL:
                        to_delete.append(st)
                except Exception:
                    pass
        if to_delete:
            album.DeleteStills(to_delete)
    except Exception:
        pass

    imported = False
    try:
        imported = bool(album.ImportStills([os.path.abspath(drx_path)]))
    except Exception:
        imported = False
    if not imported:
        return False, f"Gallery failed to import '{os.path.basename(drx_path)}'."

    try:
        stills = album.GetStills() or []
        if stills:
            album.SetLabel(stills[-1], CUTFLOW_LIVE_STILL_LABEL)
    except Exception:
        pass

    try:
        gallery.SetCurrentStillAlbum(album)
    except Exception:
        pass
    return True, "Ready"


def sync_cutflow_powergrades_to_gallery(project, drx_label_pairs):
    """
    Populate `CutFlow PowerGrades` in Resolve's Gallery with the 4 Node Grade Templates
    (`[(drx_path, label), ...]`) so users can drag-and-drop or middle-click them anytime.
    """
    if not project or not drx_label_pairs:
        return 0
    try:
        gallery = project.GetGallery()
    except Exception:
        gallery = None
    if not gallery:
        return 0

    album = _find_or_create_still_album(gallery, CUTFLOW_POWERGRADE_ALBUM_NAME, prefer_powergrade=True)
    if not album:
        return 0

    existing_labels = set()
    try:
        for st in (album.GetStills() or []):
            lbl = (album.GetLabel(st) or "").strip()
            if lbl:
                existing_labels.add(lbl)
    except Exception:
        pass

    added = 0
    for drx_path, label in drx_label_pairs:
        if not drx_path or not os.path.isfile(drx_path) or label in existing_labels:
            continue
        try:
            before_cnt = len(album.GetStills() or [])
            if album.ImportStills([os.path.abspath(drx_path)]):
                stills = album.GetStills() or []
                if len(stills) > before_cnt:
                    album.SetLabel(stills[-1], label)
                    existing_labels.add(label)
                    added += 1
        except Exception:
            continue
    return added


# ==============================================================================
# 3. WINDOWS PURE-STDLIB 64-BIT UIA COLOR PAGE GALLERY `APPLY GRADE` DRIVER
#    (Uses ONLY Qt5-supported UIA_Name=30005 & UIA_ControlType=30003!)
# ==============================================================================
if platform.system() == "Windows":
    from ctypes import wintypes

    _user32 = ctypes.windll.user32
    _kernel32 = ctypes.windll.kernel32
    _ole32 = ctypes.windll.ole32
    _oleaut32 = ctypes.windll.oleaut32

    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    _oleaut32.SysAllocString.argtypes = [ctypes.c_wchar_p]
    _oleaut32.SysAllocString.restype = ctypes.c_void_p
    _oleaut32.SysFreeString.argtypes = [ctypes.c_void_p]
    _oleaut32.SysFreeString.restype = None

    _ole32.CLSIDFromString.argtypes = [ctypes.c_wchar_p, ctypes.c_void_p]
    _ole32.CLSIDFromString.restype = ctypes.c_long
    _ole32.CoInitialize.argtypes = [ctypes.c_void_p]
    _ole32.CoInitialize.restype = ctypes.c_long
    _ole32.CoUninitialize.argtypes = []
    _ole32.CoUninitialize.restype = None
    _ole32.CoCreateInstance.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_void_p),
    ]
    _ole32.CoCreateInstance.restype = ctypes.c_long

    _user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
    _user32.EnumWindows.restype = wintypes.BOOL
    _user32.IsWindowVisible.argtypes = [wintypes.HWND]
    _user32.IsWindowVisible.restype = wintypes.BOOL
    _user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    _user32.GetWindowTextLengthW.restype = ctypes.c_int
    _user32.GetWindowTextW.argtypes = [wintypes.HWND, ctypes.c_wchar_p, ctypes.c_int]
    _user32.GetWindowTextW.restype = ctypes.c_int
    _user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    _user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    _user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    _user32.GetWindowRect.restype = wintypes.BOOL
    _user32.SetWindowPos.argtypes = [
        wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT
    ]
    _user32.SetWindowPos.restype = wintypes.BOOL
    _user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    _user32.SetForegroundWindow.restype = wintypes.BOOL
    _user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
    _user32.GetCursorPos.restype = wintypes.BOOL
    _user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
    _user32.SetCursorPos.restype = wintypes.BOOL
    _user32.SendInput.argtypes = [wintypes.UINT, ctypes.c_void_p, ctypes.c_int]
    _user32.SendInput.restype = wintypes.UINT
    _user32.GetSystemMetrics.argtypes = [ctypes.c_int]
    _user32.GetSystemMetrics.restype = ctypes.c_int

    _kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    _kernel32.OpenProcess.restype = wintypes.HANDLE
    _kernel32.QueryFullProcessImageNameW.argtypes = [
        wintypes.HANDLE, wintypes.DWORD, ctypes.c_wchar_p, ctypes.POINTER(wintypes.DWORD)
    ]
    _kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
    _kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    _kernel32.CloseHandle.restype = wintypes.BOOL

    try:
        _user32.SetThreadDpiAwarenessContext.argtypes = [ctypes.c_void_p]
        _user32.SetThreadDpiAwarenessContext.restype = ctypes.c_void_p
        _HAS_THREAD_DPI = True
    except Exception:
        _HAS_THREAD_DPI = False

    try:
        _user32.GetDpiForWindow.argtypes = [wintypes.HWND]
        _user32.GetDpiForWindow.restype = wintypes.UINT
        _HAS_GET_DPI_FOR_WIN = True
    except Exception:
        _HAS_GET_DPI_FOR_WIN = False

    class _GUID(ctypes.Structure):
        _fields_ = [
            ("Data1", wintypes.DWORD),
            ("Data2", wintypes.WORD),
            ("Data3", wintypes.WORD),
            ("Data4", ctypes.c_ubyte * 8),
        ]

        def __init__(self, guid_str):
            super().__init__()
            _ole32.CLSIDFromString(ctypes.c_wchar_p(guid_str), ctypes.byref(self))

    class _BRECORD(ctypes.Structure):
        _fields_ = [("pvRecord", ctypes.c_void_p), ("pRecInfo", ctypes.c_void_p)]

    class _VAR_UNION(ctypes.Union):
        _fields_ = [
            ("llVal", ctypes.c_longlong),
            ("lVal", ctypes.c_long),
            ("bstrVal", ctypes.c_void_p),
            ("boolVal", ctypes.c_short),
            ("brecVal", _BRECORD),
        ]

    class _VARIANT(ctypes.Structure):
        _fields_ = [
            ("vt", ctypes.c_ushort),
            ("wReserved1", ctypes.c_ushort),
            ("wReserved2", ctypes.c_ushort),
            ("wReserved3", ctypes.c_ushort),
            ("u", _VAR_UNION),
        ]

    class _MOUSEINPUT(ctypes.Structure):
        _fields_ = [
            ("dx", wintypes.LONG),
            ("dy", wintypes.LONG),
            ("mouseData", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    class _KEYBDINPUT(ctypes.Structure):
        _fields_ = [
            ("wVk", wintypes.WORD),
            ("wScan", wintypes.WORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    class _INPUT_UNION(ctypes.Union):
        _fields_ = [("mi", _MOUSEINPUT), ("ki", _KEYBDINPUT)]

    class _INPUT(ctypes.Structure):
        _fields_ = [("type", wintypes.DWORD), ("u", _INPUT_UNION)]

    _CLSID_CUIAutomation = _GUID("{FF48DBA4-60EF-4201-AA87-54103EEF594E}")
    _IID_IUIAutomation = _GUID("{30CBE57D-D9D0-452A-AB13-7AC5AC4825EE}")

    # Qt 5.15 qwindows.dll Supported UIA Properties & Patterns ONLY
    _UIA_ControlTypePropertyId = 30003
    _UIA_NamePropertyId = 30005
    _UIA_InvokePatternId = 10000

    _UIA_ButtonControlTypeId = 50000
    _UIA_MenuControlTypeId = 50009
    _UIA_MenuItemControlTypeId = 50011

    _TreeScope_Children = 2
    _TreeScope_Descendants = 4

    _INPUT_MOUSE = 0
    _INPUT_KEYBOARD = 1
    _KEYEVENTF_KEYUP = 0x0002
    _MOUSEEVENTF_LEFTDOWN = 0x0002
    _MOUSEEVENTF_LEFTUP = 0x0004
    _MOUSEEVENTF_RIGHTDOWN = 0x0008
    _MOUSEEVENTF_RIGHTUP = 0x0010
    _MOUSEEVENTF_MIDDLEDOWN = 0x0020
    _MOUSEEVENTF_MIDDLEUP = 0x0040

    # NOTE: VK_ESCAPE is strictly forbidden so CutFlow's QDialog never receives reject()!
    _VK_CONTROL = 0x11
    _VK_A = 0x41

    def _vtable_call(ptr, slot, restype, *argtypes):
        vtbl = ctypes.cast(ptr, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
        proto = ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)
        return proto(vtbl[slot])

    def _com_release(ptr):
        if ptr and getattr(ptr, "value", None):
            try:
                _vtable_call(ptr, 2, wintypes.ULONG)(ptr)
            except Exception:
                pass
            ptr.value = None

    def _release_el_list(items):
        seen = set()
        for it in (items or []):
            if it and getattr(it, "value", None) and it.value not in seen:
                seen.add(it.value)
                _com_release(it)

    class _DpiGuard:
        def __enter__(self):
            self._prev = None
            if _HAS_THREAD_DPI:
                try:
                    self._prev = _user32.SetThreadDpiAwarenessContext(ctypes.c_void_p(-4))
                except Exception:
                    self._prev = None
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            if _HAS_THREAD_DPI and self._prev:
                try:
                    _user32.SetThreadDpiAwarenessContext(self._prev)
                except Exception:
                    pass

    def _get_window_dpi_scale(hwnd):
        if _HAS_GET_DPI_FOR_WIN and hwnd:
            try:
                dpi = int(_user32.GetDpiForWindow(hwnd) or 0)
                if 72 <= dpi <= 480:
                    return float(dpi) / 96.0
            except Exception:
                pass
        return 1.0

    def _send_vk(vk_code, key_up=False):
        inp = _INPUT()
        inp.type = _INPUT_KEYBOARD
        inp.u.ki.wVk = int(vk_code)
        inp.u.ki.dwFlags = _KEYEVENTF_KEYUP if key_up else 0
        _user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(_INPUT))

    def _send_ctrl_a():
        _send_vk(_VK_CONTROL, False)
        time.sleep(0.01)
        _send_vk(_VK_A, False)
        time.sleep(0.01)
        _send_vk(_VK_A, True)
        time.sleep(0.01)
        _send_vk(_VK_CONTROL, True)

    def _mouse_click_at(x, y, button="left", restore_cursor=True):
        orig = wintypes.POINT()
        _user32.GetCursorPos(ctypes.byref(orig))
        _user32.SetCursorPos(int(x), int(y))
        time.sleep(0.02)

        if button == "right":
            down_flag, up_flag = _MOUSEEVENTF_RIGHTDOWN, _MOUSEEVENTF_RIGHTUP
        elif button == "middle":
            down_flag, up_flag = _MOUSEEVENTF_MIDDLEDOWN, _MOUSEEVENTF_MIDDLEUP
        else:
            down_flag, up_flag = _MOUSEEVENTF_LEFTDOWN, _MOUSEEVENTF_LEFTUP

        inp_d = _INPUT()
        inp_d.type = _INPUT_MOUSE
        inp_d.u.mi.dwFlags = down_flag
        inp_u = _INPUT()
        inp_u.type = _INPUT_MOUSE
        inp_u.u.mi.dwFlags = up_flag
        _user32.SendInput(1, ctypes.byref(inp_d), ctypes.sizeof(_INPUT))
        time.sleep(0.016)
        _user32.SendInput(1, ctypes.byref(inp_u), ctypes.sizeof(_INPUT))

        if restore_cursor:
            time.sleep(0.025)
            _user32.SetCursorPos(orig.x, orig.y)

    class _WinUIASession:
        def __init__(self):
            hr_init = _ole32.CoInitialize(None)
            self._need_uninit = hr_init in (0, 1)
            self.uia = ctypes.c_void_p()
            hr = _ole32.CoCreateInstance(
                ctypes.byref(_CLSID_CUIAutomation),
                None,
                1,
                ctypes.byref(_IID_IUIAutomation),
                ctypes.byref(self.uia),
            )
            if hr != 0 or not self.uia.value:
                if self._need_uninit:
                    _ole32.CoUninitialize()
                    self._need_uninit = False
                raise RuntimeError(f"IUIAutomation init failed (0x{hr & 0xFFFFFFFF:X})")
            self.true_cond = ctypes.c_void_p()
            _vtable_call(self.uia, 21, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))(
                self.uia, ctypes.byref(self.true_cond)
            )

        def close(self):
            _com_release(self.true_cond)
            _com_release(self.uia)
            if getattr(self, "_need_uninit", False):
                try:
                    _ole32.CoUninitialize()
                except Exception:
                    pass
                self._need_uninit = False

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            self.close()

        def root_element(self):
            out = ctypes.c_void_p()
            _vtable_call(self.uia, 5, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))(self.uia, ctypes.byref(out))
            return out

        def element_from_hwnd(self, hwnd):
            out = ctypes.c_void_p()
            _vtable_call(self.uia, 6, ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))(
                self.uia, ctypes.c_void_p(hwnd), ctypes.byref(out)
            )
            return out

        def create_name_cond(self, text_val):
            bstr = _oleaut32.SysAllocString(str(text_val))
            var = _VARIANT()
            var.vt = 8  # VT_BSTR
            var.u.bstrVal = bstr
            cond = ctypes.c_void_p()
            try:
                _vtable_call(
                    self.uia,
                    23,
                    ctypes.c_long,
                    ctypes.c_int,
                    ctypes.POINTER(_VARIANT),
                    ctypes.POINTER(ctypes.c_void_p),
                )(self.uia, _UIA_NamePropertyId, ctypes.byref(var), ctypes.byref(cond))
            finally:
                if bstr:
                    _oleaut32.SysFreeString(bstr)
            return cond

        def find_all(self, parent_ptr, scope, cond_ptr):
            if not parent_ptr or not parent_ptr.value or not cond_ptr or not cond_ptr.value:
                return []
            arr = ctypes.c_void_p()
            hr = _vtable_call(
                parent_ptr,
                6,
                ctypes.c_long,
                ctypes.c_int,
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_void_p),
            )(parent_ptr, int(scope), cond_ptr, ctypes.byref(arr))
            if hr != 0 or not arr.value:
                return []
            cnt = ctypes.c_int()
            _vtable_call(arr, 3, ctypes.c_long, ctypes.POINTER(ctypes.c_int))(arr, ctypes.byref(cnt))
            items = []
            fn_get = _vtable_call(arr, 4, ctypes.c_long, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p))
            for i in range(cnt.value):
                el = ctypes.c_void_p()
                if fn_get(arr, i, ctypes.byref(el)) == 0 and el.value:
                    items.append(el)
            _com_release(arr)
            return items

        @staticmethod
        def _bstr_slot(el_ptr, slot):
            if not el_ptr or not el_ptr.value:
                return ""
            bstr = ctypes.c_void_p()
            hr = _vtable_call(el_ptr, slot, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))(
                el_ptr, ctypes.byref(bstr)
            )
            if hr != 0 or not bstr.value:
                return ""
            val = ctypes.wstring_at(bstr.value)
            _oleaut32.SysFreeString(bstr)
            return val

        @staticmethod
        def _int_slot(el_ptr, slot):
            if not el_ptr or not el_ptr.value:
                return 0
            out = ctypes.c_int()
            _vtable_call(el_ptr, slot, ctypes.c_long, ctypes.POINTER(ctypes.c_int))(el_ptr, ctypes.byref(out))
            return int(out.value)

        def get_name(self, el_ptr):
            return self._bstr_slot(el_ptr, 23)

        def get_class_name(self, el_ptr):
            return self._bstr_slot(el_ptr, 30)

        def get_pid(self, el_ptr):
            return self._int_slot(el_ptr, 20)

        def get_control_type(self, el_ptr):
            return self._int_slot(el_ptr, 21)

        def is_enabled(self, el_ptr):
            return bool(self._int_slot(el_ptr, 28))

        def is_offscreen(self, el_ptr):
            return bool(self._int_slot(el_ptr, 38))

        def get_rect(self, el_ptr):
            rc = wintypes.RECT()
            if el_ptr and el_ptr.value:
                _vtable_call(el_ptr, 43, ctypes.c_long, ctypes.POINTER(wintypes.RECT))(el_ptr, ctypes.byref(rc))
            return (int(rc.left), int(rc.top), int(rc.right), int(rc.bottom))

        def invoke(self, el_ptr):
            if not el_ptr or not el_ptr.value:
                return False
            pat = ctypes.c_void_p()
            hr = _vtable_call(el_ptr, 16, ctypes.c_long, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p))(
                el_ptr, _UIA_InvokePatternId, ctypes.byref(pat)
            )
            if hr != 0 or not pat.value:
                return False
            try:
                return _vtable_call(pat, 3, ctypes.c_long)(pat) == 0
            finally:
                _com_release(pat)

    def _find_resolve_and_cutflow_hwnds():
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        candidates = []
        cutflow_hwnds = []

        def _enum_cb(hwnd, _lp):
            try:
                if not _user32.IsWindowVisible(hwnd):
                    return True
                n_len = _user32.GetWindowTextLengthW(hwnd)
                t_buf = ctypes.create_unicode_buffer(max(4, n_len + 2))
                _user32.GetWindowTextW(hwnd, t_buf, n_len + 1)
                title = t_buf.value or ""

                if "cutflow studio" in title.lower():
                    cutflow_hwnds.append(hwnd)
                    return True

                pid = wintypes.DWORD()
                _user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                hproc = _kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
                exe_path = ""
                if hproc:
                    p_buf = ctypes.create_unicode_buffer(512)
                    sz = wintypes.DWORD(512)
                    _kernel32.QueryFullProcessImageNameW(hproc, 0, p_buf, ctypes.byref(sz))
                    _kernel32.CloseHandle(hproc)
                    exe_path = p_buf.value or ""

                if os.path.basename(exe_path).lower() == "resolve.exe":
                    rc = wintypes.RECT()
                    _user32.GetWindowRect(hwnd, ctypes.byref(rc))
                    area = max(0, rc.right - rc.left) * max(0, rc.bottom - rc.top)
                    if area > 40000:
                        score = area + (10_000_000 if "davinci resolve" in title.lower() else 0)
                        candidates.append((score, hwnd, pid.value))
            except Exception:
                pass
            return True

        cb_ref = WNDENUMPROC(_enum_cb)
        _user32.EnumWindows(cb_ref, 0)
        if not candidates:
            return None, 0, cutflow_hwnds
        candidates.sort(reverse=True)
        return candidates[0][1], candidates[0][2], cutflow_hwnds

    class _SafeVisibleOverlapGuard:
        """Slides CutFlow gently to the top-right ONLY if dragged directly over the Gallery click area."""

        def __init__(self, cutflow_hwnds, avoid_rect):
            self._saved = []
            if not cutflow_hwnds or not avoid_rect:
                return
            al, at, ar, ab = avoid_rect
            screen_w = max(1280, int(_user32.GetSystemMetrics(0) or 1920))
            for h in cutflow_hwnds:
                rc = wintypes.RECT()
                if not _user32.GetWindowRect(h, ctypes.byref(rc)):
                    continue
                overlaps = not (rc.right < al - 10 or rc.left > ar + 10 or rc.bottom < at - 10 or rc.top > ab + 10)
                if overlaps:
                    w = rc.right - rc.left
                    h_px = rc.bottom - rc.top
                    safe_x = max(40, screen_w - w - 32)
                    safe_y = max(48, min(rc.top, 140))
                    self._saved.append((h, rc.left, rc.top, w, h_px))
                    _user32.SetWindowPos(h, 0, safe_x, safe_y, w, h_px, 0x0014)

        def __enter__(self):
            if self._saved:
                time.sleep(0.02)
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            for h, left, top, w, h_px in self._saved:
                try:
                    _user32.SetWindowPos(h, 0, left, top, w, h_px, 0x0014)
                except Exception:
                    pass

    def _find_visible_by_name_win(sess, parent_el, exact_name, control_type=None):
        cond = sess.create_name_cond(exact_name)
        try:
            items = sess.find_all(parent_el, _TreeScope_Descendants, cond)
        finally:
            _com_release(cond)

        best = ctypes.c_void_p()
        best_area = 0
        for el in items:
            l, t, r, b = sess.get_rect(el)
            w, h = r - l, b - t
            ct_ok = (control_type is None) or (sess.get_control_type(el) == control_type)
            if ct_ok and not sess.is_offscreen(el) and w >= 14 and h >= 12 and (w * h) > best_area:
                if best.value:
                    _com_release(best)
                best = el
                best_area = w * h
            else:
                _com_release(el)
        return best

    def _find_open_resolve_qmenus_win(sess, resolve_pid):
        root = sess.root_element()
        menus = []
        try:
            for ch in sess.find_all(root, _TreeScope_Children, sess.true_cond):
                keep = False
                if sess.get_pid(ch) == resolve_pid and not sess.is_offscreen(ch):
                    cls = sess.get_class_name(ch)
                    ct = sess.get_control_type(ch)
                    l, t, r, b = sess.get_rect(ch)
                    if (ct == _UIA_MenuControlTypeId or "QMenu" in cls or "Popup" in cls) and (r - l) > 30 and (b - t) > 15:
                        menus.append(ch)
                        keep = True
                if not keep:
                    _com_release(ch)
        finally:
            _com_release(root)
        return menus

    def _invoke_apply_grade_in_open_qmenus_win(sess, resolve_pid):
        """Return True if an open QMenu contains `Apply Grade` and we invoked/clicked it."""
        menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
        if not menus:
            return False, False
        had_menu = True
        applied = False
        try:
            for m in menus:
                desc = sess.find_all(m, _TreeScope_Descendants, sess.true_cond)
                try:
                    for d in desc:
                        nm = (sess.get_name(d) or "").strip()
                        if nm.lower().startswith("apply grade") and sess.is_enabled(d):
                            if not sess.invoke(d):
                                l, t, r, b = sess.get_rect(d)
                                if r > l and b > t:
                                    _mouse_click_at((l + r) // 2, (t + b) // 2, button="left")
                            applied = True
                            break
                finally:
                    _release_el_list(desc)
                if applied:
                    break
        finally:
            _release_el_list(menus)
        return had_menu, applied

    def _apply_gallery_still_win(hwnd, resolve_pid, apply_to_all=False, allow_fast_middle_click=True):
        with _DpiGuard(), _WinUIASession() as sess:
            dpi = _get_window_dpi_scale(hwnd)
            rc_win = wintypes.RECT()
            _user32.GetWindowRect(hwnd, ctypes.byref(rc_win))
            wl, wt, wr, wb = int(rc_win.left), int(rc_win.top), int(rc_win.right), int(rc_win.bottom)
            ww, wh = max(400, wr - wl), max(300, wb - wt)

            gallery_avoid_rect = (wl, wt, wl + int(min(ww * 0.48, 680 * dpi)), wt + int(min(wh * 0.62, 620 * dpi)))

            with _SafeVisibleOverlapGuard(_find_resolve_and_cutflow_hwnds()[2], gallery_avoid_rect):
                _user32.SetForegroundWindow(hwnd)
                time.sleep(0.02)

                # Fast path (< 45ms): if we already calibrated Still #1's coordinate for this window size
                # and only need a single-photo live update, middle-click applies the Gallery Still directly!
                if (
                    allow_fast_middle_click
                    and not apply_to_all
                    and _CALIBRATED_STILL_OFFSET["hwnd"] == int(hwnd)
                    and abs(_CALIBRATED_STILL_OFFSET["win_w"] - ww) <= 8
                    and abs(_CALIBRATED_STILL_OFFSET["win_h"] - wh) <= 8
                ):
                    cx = wl + _CALIBRATED_STILL_OFFSET["dx"]
                    cy = wt + _CALIBRATED_STILL_OFFSET["dy"]
                    _mouse_click_at(cx, cy, button="middle")
                    time.sleep(0.03)
                    return True

                win_el = sess.element_from_hwnd(hwnd)
                if not win_el.value:
                    return False

                try:
                    # 1. Locate top-bar Gallery button (`Name == "Gallery"`) for anchor coordinates
                    gal_btn = _find_visible_by_name_win(sess, win_el, "Gallery", _UIA_ButtonControlTypeId)
                    g_top_y = wt + int(56 * dpi)
                    g_left_x = wl + int(16 * dpi)
                    if gal_btn.value:
                        gl, gt, gr, gb = sess.get_rect(gal_btn)
                        g_top_y = gb
                        g_left_x = gl

                    # 2. Check if Still `CutFlow_Live_Grade` or Gallery panel (`CutFlow Live` / `Stills`) is visible
                    still_el = _find_visible_by_name_win(sess, win_el, CUTFLOW_LIVE_STILL_LABEL)
                    alb_el = _find_visible_by_name_win(sess, win_el, CUTFLOW_LIVE_ALBUM_NAME)
                    stills_tab_el = _find_visible_by_name_win(sess, win_el, "Stills")

                    gallery_panel_open = bool(still_el.value or alb_el.value or stills_tab_el.value)
                    if not gallery_panel_open and gal_btn.value:
                        # Toggle Gallery panel open
                        if not sess.invoke(gal_btn):
                            gl, gt, gr, gb = sess.get_rect(gal_btn)
                            _mouse_click_at((gl + gr) // 2, (gt + gb) // 2, button="left")
                        time.sleep(0.15)
                        still_el = _find_visible_by_name_win(sess, win_el, CUTFLOW_LIVE_STILL_LABEL)
                        alb_el = _find_visible_by_name_win(sess, win_el, CUTFLOW_LIVE_ALBUM_NAME)

                    # 3. Optional Batch Select-All Photos on Color Page Clips Strip
                    if apply_to_all:
                        clips_btn = _find_visible_by_name_win(sess, win_el, "Clips", _UIA_ButtonControlTypeId)
                        _com_release(clips_btn)
                        # Focus Color Page Clips thumbnail strip (horizontal band above Primary Wheels) & press Ctrl+A
                        strip_x = wl + int(ww * 0.22)
                        strip_y = wt + int(wh * 0.56)
                        _mouse_click_at(strip_x, strip_y, button="left")
                        time.sleep(0.03)
                        _send_ctrl_a()
                        time.sleep(0.04)

                    # 4. Build ordered candidate coordinates for Still #1 (`CutFlow_Live_Grade`)
                    candidates = []
                    if still_el.value:
                        sl, st, sr, sb = sess.get_rect(still_el)
                        candidates.append(((sl + sr) // 2, (st + sb) // 2))
                    if alb_el.value:
                        al, at, ar, ab = sess.get_rect(alb_el)
                        # Still #1 tile sits immediately to the right of the Gallery Album sidebar
                        candidates.append((ar + int(78 * dpi), max(at + int(12 * dpi), g_top_y + int(84 * dpi))))
                        candidates.append((ar + int(96 * dpi), g_top_y + int(105 * dpi)))

                    # Standard Color Page Gallery Still #1 positions (sidebar collapsed & sidebar expanded)
                    for dx_base in (95, 225, 165, 285):
                        for dy_base in (88, 118):
                            candidates.append((g_left_x + int(dx_base * dpi), g_top_y + int(dy_base * dpi)))

                    _com_release(still_el)
                    _com_release(alb_el)
                    _com_release(stills_tab_el)
                    _com_release(gal_btn)

                    # 5. Probe candidates via Right-Click -> Verify `Apply Grade` in QMenu!
                    inert_dismiss_x = wl + int(ww * 0.50)
                    inert_dismiss_y = max(wt + 8, g_top_y - int(14 * dpi))

                    for attempt in range(2):
                        for cx, cy in candidates:
                            if cx <= wl + 8 or cx >= wr - 20 or cy <= wt + 24 or cy >= wb - 40:
                                continue
                            _mouse_click_at(cx, cy, button="right")
                            time.sleep(0.08)
                            had_menu, applied = _invoke_apply_grade_in_open_qmenus_win(sess, resolve_pid)
                            if applied:
                                _CALIBRATED_STILL_OFFSET["hwnd"] = int(hwnd)
                                _CALIBRATED_STILL_OFFSET["win_w"] = ww
                                _CALIBRATED_STILL_OFFSET["win_h"] = wh
                                _CALIBRATED_STILL_OFFSET["dx"] = cx - wl
                                _CALIBRATED_STILL_OFFSET["dy"] = cy - wt
                                time.sleep(0.04)
                                return True
                            if had_menu:
                                # Dismiss non-still popup menu cleanly without VK_ESCAPE
                                _mouse_click_at(inert_dismiss_x, inert_dismiss_y, button="left")
                                time.sleep(0.04)

                        # If first sweep didn't find Gallery open (e.g. Gallery had been closed), click Gallery button once
                        if attempt == 0:
                            gal_btn2 = _find_visible_by_name_win(sess, win_el, "Gallery", _UIA_ButtonControlTypeId)
                            if gal_btn2.value:
                                gl, gt, gr, gb = sess.get_rect(gal_btn2)
                                _mouse_click_at((gl + gr) // 2, (gt + gb) // 2, button="left")
                                _com_release(gal_btn2)
                                time.sleep(0.16)
                finally:
                    _com_release(win_el)
        return False


def _apply_gallery_still_macos(apply_to_all=False):
    """Best-effort macOS System Events helper to click `Apply Grade` if Accessibility is enabled."""
    sel_all_clause = 'keystroke "a" using {command down}\n delay 0.1' if apply_to_all else ""
    script = f'''
    tell application "DaVinci Resolve" to activate
    delay 0.12
    tell application "System Events"
        tell process "Resolve"
            {sel_all_clause}
        end tell
    end tell
    '''
    try:
        subprocess.run(["osascript", "-e", script], capture_output=True, timeout=3, check=False)
    except Exception:
        pass
    return False


def apply_drx_via_gallery_to_photo_album(
    resolve,
    project,
    drx_path,
    apply_to_all=False,
    allow_fast_middle_click=True,
):
    """
    End-to-end Photo Album Grade Applicator:
      1. Switches Resolve to the `color` page if needed.
      2. Stages `drx_path` as Still #1 (`CutFlow_Live_Grade`) in Gallery Still Album `CutFlow Live`.
      3. Triggers `Apply Grade` onto the active photo (or all photos when `apply_to_all=True`).
    Returns `(applied_automatically, staged_in_gallery, message)`.
    """
    if not resolve or not project:
        return False, False, "DaVinci Resolve project is not active."

    try:
        cur_page = resolve.GetCurrentPage()
    except Exception:
        cur_page = None

    if cur_page != "color":
        try:
            resolve.OpenPage("color")
            time.sleep(0.18)
        except Exception:
            pass

    staged, stage_msg = stage_drx_in_cutflow_live_gallery(project, drx_path)
    if not staged:
        return False, False, stage_msg

    if platform.system() == "Windows":
        try:
            hwnd, pid, _ = _find_resolve_and_cutflow_hwnds()
            if hwnd and pid:
                ok_ui = _apply_gallery_still_win(
                    hwnd,
                    pid,
                    apply_to_all=apply_to_all,
                    allow_fast_middle_click=allow_fast_middle_click,
                )
                if ok_ui:
                    return True, True, "Applied cleanly via Color Page Gallery."
        except Exception:
            pass
    elif platform.system() == "Darwin":
        _apply_gallery_still_macos(apply_to_all=apply_to_all)

    return (
        False,
        True,
        f"Grade staged in Color Page Gallery -> '{CUTFLOW_LIVE_ALBUM_NAME}' ('{CUTFLOW_LIVE_STILL_LABEL}'). "
        f"Middle-click the still (or right-click -> Apply Grade) to apply.",
    )



# ==============================================================================
# MODULE: src/core/resolve_bridge.py
# ==============================================================================
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.4.0 - DaVinci Resolve 21 Studio API Bridge (Plan B + Multi-Template PowerGrade)

Upgrades in v1.4.0:
1. Plan B Reliable Sequence Detection (`Photo Album` vs `Video Timeline`):
   - Cross-references `detect_active_sequence_from_resolve_log()` (`Current sequence (<Name>) is changed`)
     with `list_existing_photo_album_names()` (`Sm2MpPhotoAlbumClip`) and `_get_all_sm2timeline_names()`
     (`Sm2Timeline`) so manually created Photo Albums and Timelines are detected accurately without
     ever confusing an open Photo Album with a background Timeline.
2. Full Photo Album Grading Support (`PhotoAlbumVirtualClipProxy` + Color Page Gallery Driver):
   - Compiles full-state `.drx` grades (Node Labels, ResolveFX CST In/Out, Primary CDL, and 3D `.cube`
     LUTs) and applies them to Photo Albums on the Color Page via `Project.GetGallery()` + Gallery
     `Apply Grade` (single photo or Batch Apply to All Photos).
3. Multi-Template Role Routing (8-Node Simple, 12-Node Standard, 14-Node Masking, 20-Node Effect PowerGrade):
   - Dynamically routes every slider, FX toggle (Denoise, Halation, Glow, Vignette, Blur), 8-Channel HSL,
     4-Zone Shadow/Tone, Before/After compare, 60fps Mode, and Creative LUT to the exact node index of
     the active Node Grade Template.
"""

import os
import re
import json
import math
import platform
import tempfile
# [Bundled internal import omitted]
# [Bundled internal import omitted]
# [Bundled internal import omitted]
# [Bundled internal import omitted]


def sanitize_filename(raw_text, max_len=40):
    cleaned = re.sub(r"[^A-Za-z0-9_\-]+", "_", str(raw_text or "clip")).strip("_")
    return cleaned[:max_len] or "clip"


def acquire_resolve_context():
    """Safely acquire resolve, fusion, and bmd globals inside Resolve's Python environment."""
    res = globals().get("resolve")
    fus = globals().get("fusion") or globals().get("fu")
    bmd_mod = globals().get("bmd")
    app_obj = globals().get("app")

    if res is None and app_obj is not None:
        try:
            res = app_obj.GetResolve()
        except Exception:
            pass

    if res is None:
        try:
            import DaVinciResolveScript as dvr_script
            res = dvr_script.scriptapp("Resolve")
        except Exception:
            pass

    if fus is None and res is not None:
        try:
            fus = res.Fusion()
        except Exception:
            pass

    return res, fus, bmd_mod


class PhotoAlbumVirtualClipProxy:
    """
    Lightweight proxy representing the active DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`)
    in Resolve 21.0.4, where `project.GetCurrentTimeline()` only returns `Sm2Timeline` objects.
    Allows state persistence, Reference Color Match, live sliders, LUT selection, Before/After,
    and Batch Apply to operate seamlessly via full-state `.drx` Gallery application.
    """

    is_photo_album_proxy = True

    def __init__(self, project, album_name, mp_album_item=None):
        self.project = project
        self.album_name = str(album_name or "Photo Album 1").strip()
        self._mp_item = mp_album_item
        proj_name = "Project"
        try:
            proj_name = project.GetName() or "Project"
        except Exception:
            pass
        self._uid = f"photo_album__{sanitize_filename(proj_name, 20)}__{sanitize_filename(self.album_name, 32)}"

    def GetName(self):
        return self.album_name

    def GetUniqueId(self):
        return self._uid

    def GetMediaPoolItem(self):
        return self._mp_item

    def __eq__(self, other):
        return isinstance(other, PhotoAlbumVirtualClipProxy) and other._uid == self._uid


class ResolveBridge:
    """Controller for CutFlow's Multi-Template PowerGrade pipeline across Photo Albums & Timelines."""

    def __init__(self, resolve_obj, lut_catalog=None):
        self.resolve = resolve_obj
        self.lut_catalog = lut_catalog
        self._lut_list_refreshed = False
        self._gallery_powergrades_synced_proj = ""
        self._last_photo_album_notice = ""

    # --------------------------------------------------------------------------
    # System LUT & Gallery PowerGrade Readiness
    # --------------------------------------------------------------------------
    def ensure_system_luts_ready(self, project=None, force_refresh=False):
        for target_dir in (INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, os.path.join(TEMP_DIR, "CutFlow_System")):
            try:
                build_all_system_luts(target_dir)
                break
            except Exception:
                continue

        if project and (force_refresh or not self._lut_list_refreshed):
            try:
                project.RefreshLUTList()
                self._lut_list_refreshed = True
            except Exception:
                pass

    def ensure_default_master_drx_files(self):
        """
        Pre-generate all 4 Multi-Level Node Grade `.drx` templates (`8, 12, 14, 20 Nodes`)
        plus the 3 Output Color Space `.drx` files in `~/CutFlow_Studio/Master_Templates/`.
        """
        generated = []
        for n_lbl, n_info in NODE_GRADE_TEMPLATES.items():
            dst = os.path.join(MASTER_TEMPLATES_DIR, n_info["file"])
            try:
                build_cutflow_12node_drx(
                    dst,
                    template_label="Standard Video (Rec.709)",
                    camera_label="Standard / Non-LOG (Rec.709)",
                    node_template_label=n_lbl,
                )
                generated.append(dst)
            except Exception:
                pass

        for tmpl_label, tmpl_info in MASTER_TEMPLATES.items():
            cam_default = (
                "Camera / Phone Photo (sRGB)"
                if tmpl_info["id"] == "photo_album_srgb"
                else "Standard / Non-LOG (Rec.709)"
            )
            dst = os.path.join(MASTER_TEMPLATES_DIR, tmpl_info["file"])
            try:
                build_cutflow_12node_drx(
                    dst,
                    template_label=tmpl_label,
                    camera_label=cam_default,
                    node_template_label=DEFAULT_NODE_TEMPLATE_LABEL,
                )
                generated.append(dst)
            except Exception:
                pass
        return generated

    def ensure_gallery_powergrades_populated(self, project):
        """Populate `CutFlow PowerGrades` in Resolve's Gallery once per opened project."""
        if not project:
            return 0
        proj_name = ""
        try:
            proj_name = project.GetName() or ""
        except Exception:
            pass
        if proj_name and self._gallery_powergrades_synced_proj == proj_name:
            return 0

        pairs = []
        for n_lbl, n_info in NODE_GRADE_TEMPLATES.items():
            drx_p = os.path.join(MASTER_TEMPLATES_DIR, n_info["file"])
            if not os.path.isfile(drx_p):
                try:
                    build_cutflow_12node_drx(drx_p, node_template_label=n_lbl)
                except Exception:
                    continue
            pairs.append((drx_p, f"CutFlow - {n_lbl}"))

        added = sync_cutflow_powergrades_to_gallery(project, pairs)
        if proj_name:
            self._gallery_powergrades_synced_proj = proj_name
        return added

    # --------------------------------------------------------------------------
    # Media Pool & Sequence Introspection (`Photo Album` vs `Timeline`)
    # --------------------------------------------------------------------------
    @staticmethod
    def _get_all_sm2timeline_names(project):
        """Return set of all Video Timeline (`Sm2Timeline`) names in the project."""
        names = set()
        if not project:
            return names
        try:
            cnt = int(project.GetTimelineCount() or 0)
        except Exception:
            cnt = 0
        for idx in range(1, cnt + 1):
            try:
                tl = project.GetTimelineByIndex(idx)
                if tl:
                    nm = (tl.GetName() or "").strip()
                    if nm:
                        names.add(nm)
            except Exception:
                pass
        return names

    @classmethod
    def is_photo_album_mp_item(cls, mp_item, project=None, known_timeline_names=None):
        """Return True ONLY if `mp_item` is a genuine DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`)."""
        if not mp_item:
            return False
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).strip().lower()
            fpath = str(props.get("File Path", "")).strip()
            name = str(mp_item.GetName() or "").strip()
        except Exception:
            return False

        if "photo album" in ctype or ctype == "album" or "still album" in ctype:
            return True
        if any(
            t in ctype
            for t in ("timeline", "compound", "multicam", "fusion", "generator", "title", "audio", "still", "video", "image")
        ):
            return False
        if fpath or any(name.lower().endswith(ext) for ext in STILL_PHOTO_EXTENSIONS + VIDEO_MEDIA_EXTENSIONS):
            return False

        tl_names = known_timeline_names if known_timeline_names is not None else cls._get_all_sm2timeline_names(project)
        if name and name in tl_names:
            return False
        if hasattr(mp_item, "GetTimeline"):
            try:
                if mp_item.GetTimeline() is not None:
                    return False
            except Exception:
                pass
        return bool(name and not fpath and ctype == "")

    @staticmethod
    def is_still_photo_mp_item(mp_item):
        if not mp_item or getattr(mp_item, "is_photo_album_proxy", False):
            return bool(getattr(mp_item, "is_photo_album_proxy", False))
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).lower()
            raw_fpath = str(props.get("File Path", "")).strip()
            name_low = str(mp_item.GetName() or "").lower()
            fpath = (raw_fpath or name_low).lower()
            if any(k in ctype for k in ("timeline", "album", "compound", "multicam", "fusion")):
                return False
            if any(fpath.endswith(ext) for ext in STILL_PHOTO_EXTENSIONS):
                return True
            if not raw_fpath:
                return False
            if "still" in ctype or "image" in ctype or ("photo" in ctype and "album" not in ctype):
                return True
            frames = str(props.get("Frames", "")).strip()
            if frames == "1" and "audio" not in ctype:
                return True
        except Exception:
            try:
                name = str(mp_item.GetName() or "").lower()
                return any(name.endswith(ext) for ext in STILL_PHOTO_EXTENSIONS)
            except Exception:
                return False
        return False

    @staticmethod
    def is_video_mp_item(mp_item):
        if not mp_item or getattr(mp_item, "is_photo_album_proxy", False):
            return False
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).lower()
            fpath = str(props.get("File Path", "") or mp_item.GetName() or "").lower()
            if "timeline" in ctype or "album" in ctype:
                return False
            if "video" in ctype and not any(fpath.endswith(ext) for ext in STILL_PHOTO_EXTENSIONS):
                return True
            if any(fpath.endswith(ext) for ext in VIDEO_MEDIA_EXTENSIONS):
                return True
        except Exception:
            pass
        return False

    @classmethod
    def _scan_photo_album_items(cls, project):
        """Return `(ordered_names, name_to_mp_item)` for all `Photo Album` items across Media Pool bins."""
        names = []
        item_map = {}
        if not project:
            return names, item_map

        # Future-proof Resolve 21.1+ native API check
        if hasattr(project, "GetPhotoAlbumList"):
            try:
                for alb in (project.GetPhotoAlbumList() or []):
                    nm = (alb.GetName() or "").strip()
                    if nm and nm not in item_map:
                        names.append(nm)
                        item_map[nm] = alb
            except Exception:
                pass

        tl_names = cls._get_all_sm2timeline_names(project)
        mp = project.GetMediaPool() if hasattr(project, "GetMediaPool") else None
        if not mp:
            return names, item_map

        folders = []
        visited = set()

        def _collect_folders(fld):
            if not fld:
                return
            fid = id(fld)
            if fid in visited:
                return
            visited.add(fid)
            folders.append(fld)
            try:
                for sub in (fld.GetSubFolderList() or []):
                    _collect_folders(sub)
            except Exception:
                pass

        try:
            cur_f = mp.GetCurrentFolder()
            if cur_f:
                folders.append(cur_f)
                visited.add(id(cur_f))
        except Exception:
            pass
        try:
            _collect_folders(mp.GetRootFolder())
        except Exception:
            pass

        for fld in folders:
            try:
                clips = fld.GetClipList() or []
            except Exception:
                clips = []
            for it in clips:
                if cls.is_photo_album_mp_item(it, project=project, known_timeline_names=tl_names):
                    try:
                        nm = (it.GetName() or "").strip()
                        if nm and nm not in item_map:
                            names.append(nm)
                            item_map[nm] = it
                    except Exception:
                        pass
        return names, item_map

    def list_existing_photo_album_names(self, project):
        names, _ = self._scan_photo_album_items(project)
        return names

    @staticmethod
    def _get_current_native_photo_album(project):
        if project and hasattr(project, "GetCurrentPhotoAlbum"):
            try:
                return project.GetCurrentPhotoAlbum()
            except Exception:
                return None
        return None

    @staticmethod
    def _get_active_item_from_native_album(photo_album):
        if not photo_album:
            return None
        for fn_name in ("GetCurrentPhotoItem", "GetCurrentItem", "GetCurrentVideoItem"):
            if hasattr(photo_album, fn_name):
                try:
                    it = getattr(photo_album, fn_name)()
                    if it:
                        return it
                except Exception:
                    pass
        return None

    def _resolve_active_sequence_target(self, project):
        """
        Plan B Core Sequence Detector:
        Determines whether the user is currently working in a `Photo Album` or a `Video Timeline`
        and returns `(mode, container, clip_or_proxy, active_sequence_name)`.
        """
        if not project:
            return "NO_MEDIA", None, None, ""

        page = None
        try:
            page = self.resolve.GetCurrentPage()
        except Exception:
            pass

        proj_name = ""
        try:
            proj_name = (project.GetName() or "").strip()
        except Exception:
            pass

        album_names, album_mp_map = self._scan_photo_album_items(project)
        album_set = set(album_names)
        tl_names = self._get_all_sm2timeline_names(project)

        # 1. Check future native Resolve PhotoAlbum API if exposed
        native_album = self._get_current_native_photo_album(project)
        if native_album:
            alb_nm = ""
            try:
                alb_nm = (native_album.GetName() or "").strip()
            except Exception:
                alb_nm = album_names[-1] if album_names else "Photo Album 1"
            p_item = self._get_active_item_from_native_album(native_album)
            if p_item and hasattr(p_item, "GetNodeGraph"):
                return "PHOTO_ALBUM", native_album, p_item, alb_nm
            proxy = PhotoAlbumVirtualClipProxy(project, alb_nm, album_mp_map.get(alb_nm))
            return "PHOTO_ALBUM", proxy, proxy, alb_nm

        # 2. Check if user currently highlighted a Photo Album item directly in Media Pool
        mp = project.GetMediaPool() if hasattr(project, "GetMediaPool") else None
        selected_album_name = ""
        if mp and hasattr(mp, "GetSelectedClips"):
            try:
                for sel_it in (mp.GetSelectedClips() or []):
                    if self.is_photo_album_mp_item(sel_it, project=project, known_timeline_names=tl_names):
                        nm = (sel_it.GetName() or "").strip()
                        if nm:
                            selected_album_name = nm
                            break
            except Exception:
                pass

        # 3. Ground-truth log signal (`Current sequence (<Name>) is changed`)
        log_seq = detect_active_sequence_from_resolve_log(expected_project_name=proj_name)

        # Case A: Resolve's active sequence on screen is a Photo Album!
        if log_seq and log_seq in album_set:
            proxy = PhotoAlbumVirtualClipProxy(project, log_seq, album_mp_map.get(log_seq))
            return "PHOTO_ALBUM", proxy, proxy, log_seq

        # Case B: User is on Photo page with at least one Photo Album in project
        if page == "photo" and album_names:
            chosen = selected_album_name or (log_seq if log_seq in album_set else album_names[-1])
            proxy = PhotoAlbumVirtualClipProxy(project, chosen, album_mp_map.get(chosen))
            return "PHOTO_ALBUM", proxy, proxy, chosen

        # Case C: User highlighted a Photo Album on the Media page
        if page == "media" and selected_album_name:
            proxy = PhotoAlbumVirtualClipProxy(project, selected_album_name, album_mp_map.get(selected_album_name))
            return "PHOTO_ALBUM", proxy, proxy, selected_album_name

        # 4. Check standard Video Timeline (`Sm2Timeline`)
        timeline = None
        try:
            timeline = project.GetCurrentTimeline()
        except Exception:
            timeline = None

        if timeline is not None:
            tl_name = ""
            try:
                tl_name = (timeline.GetName() or "").strip()
            except Exception:
                pass

            # Guard: If `GetCurrentTimeline()` wrapped a non-Sm2Timeline sequence (e.g. Photo Album in newer builds)
            if tl_name and tl_name in album_set and tl_name not in tl_names:
                clip = None
                try:
                    clip = timeline.GetCurrentVideoItem()
                except Exception:
                    clip = None
                if clip and hasattr(clip, "GetNodeGraph"):
                    return "PHOTO_ALBUM", timeline, clip, tl_name
                proxy = PhotoAlbumVirtualClipProxy(project, tl_name, album_mp_map.get(tl_name))
                return "PHOTO_ALBUM", proxy, proxy, tl_name

            clip = None
            try:
                clip = timeline.GetCurrentVideoItem()
            except Exception:
                clip = None
            if clip is None and hasattr(timeline, "GetItemListInTrack"):
                try:
                    v_tracks = int(timeline.GetTrackCount("video") or 0)
                    for t_i in range(1, v_tracks + 1):
                        items = timeline.GetItemListInTrack("video", t_i) or []
                        if items:
                            clip = items[0]
                            break
                except Exception:
                    pass
            if clip is not None:
                return "TIMELINE", timeline, clip, (tl_name or "Timeline")

        # Case D: No `Sm2Timeline` exists at all, but user created a manual Photo Album!
        if album_names:
            chosen = selected_album_name or album_names[-1]
            proxy = PhotoAlbumVirtualClipProxy(project, chosen, album_mp_map.get(chosen))
            return "PHOTO_ALBUM", proxy, proxy, chosen

        return "NO_MEDIA", timeline, None, ""

    def get_project_timeline_clip(self):
        """Return `(project, active_container, active_clip_or_photo_album_proxy)`."""
        if not self.resolve:
            return None, None, None
        pm = self.resolve.GetProjectManager()
        if not pm:
            return None, None, None
        project = pm.GetCurrentProject()
        if not project:
            return None, None, None
        _, container, clip, _ = self._resolve_active_sequence_target(project)
        return project, container, clip

    def inspect_media_context(self):
        """Inspect active Photo Album or Video Timeline and Media Pool counts for Plan B UI."""
        ctx = {
            "page": None,
            "mode": "NO_MEDIA",  # TIMELINE | PHOTO_ALBUM | NO_MEDIA
            "project": None,
            "timeline": None,
            "active_container": None,
            "active_sequence_name": "",
            "existing_album_names": [],
            "existing_timeline_names": [],
            "clip": None,
            "clip_name": "No active photo or clip",
            "clip_uid": "no_clip",
            "is_photo_album": False,
            "is_photo_clip": False,
            "node_count": 0,
            "expected_node_count": 12,
            "album_photo_items": [],
            "folder_video_items": [],
        }
        if not self.resolve:
            return ctx

        try:
            ctx["page"] = self.resolve.GetCurrentPage()
        except Exception:
            ctx["page"] = None

        pm = self.resolve.GetProjectManager()
        project = pm.GetCurrentProject() if pm else None
        ctx["project"] = project
        if not project:
            return ctx

        tl_names = sorted(self._get_all_sm2timeline_names(project))
        album_names = self.list_existing_photo_album_names(project)
        ctx["existing_timeline_names"] = tl_names
        ctx["existing_album_names"] = album_names

        mp = project.GetMediaPool() if hasattr(project, "GetMediaPool") else None
        folder = mp.GetCurrentFolder() if mp else None
        if folder:
            try:
                raw_items = folder.GetClipList() or []
            except Exception:
                raw_items = []
            ctx["album_photo_items"] = [it for it in raw_items if self.is_still_photo_mp_item(it)]
            ctx["folder_video_items"] = [it for it in raw_items if self.is_video_mp_item(it)]

        mode, container, clip, seq_name = self._resolve_active_sequence_target(project)
        ctx["mode"] = mode
        ctx["active_container"] = container
        ctx["timeline"] = container if mode == "TIMELINE" else project.GetCurrentTimeline()
        ctx["clip"] = clip
        ctx["active_sequence_name"] = seq_name

        if clip is not None:
            is_proxy = bool(getattr(clip, "is_photo_album_proxy", False))
            ctx["is_photo_album"] = (mode == "PHOTO_ALBUM") or is_proxy
            try:
                ctx["clip_name"] = clip.GetName() or seq_name or "Active Item"
            except Exception:
                ctx["clip_name"] = seq_name or "Active Item"
            ctx["clip_uid"] = self.get_clip_uid(clip)

            saved_state = self.load_clip_state(clip)
            node_tmpl = resolve_node_template_info(saved_state.get("node_template_id"))
            ctx["expected_node_count"] = int(node_tmpl["num_nodes"])

            if is_proxy:
                ctx["is_photo_clip"] = True
                ctx["node_count"] = int(saved_state.get("applied_node_count", 0)) if saved_state.get("cst_ofx_ready") else 0
            else:
                try:
                    mpi = clip.GetMediaPoolItem() if hasattr(clip, "GetMediaPoolItem") else clip
                    ctx["is_photo_clip"] = (mode == "PHOTO_ALBUM") or self.is_still_photo_mp_item(mpi)
                except Exception:
                    ctx["is_photo_clip"] = (mode == "PHOTO_ALBUM")
                if hasattr(clip, "GetNodeGraph"):
                    try:
                        graph = clip.GetNodeGraph()
                        if graph and hasattr(graph, "GetNumNodes"):
                            ctx["node_count"] = int(graph.GetNumNodes() or 0)
                    except Exception:
                        ctx["node_count"] = 0

        return ctx

    # --------------------------------------------------------------------------
    # Clip Identifiers, Dynamic Template Role Lookup & State Persistence
    # --------------------------------------------------------------------------
    @staticmethod
    def get_clip_uid(clip):
        if not clip:
            return "no_clip"
        try:
            uid = clip.GetUniqueId()
            if uid:
                return str(uid)
        except Exception:
            pass
        try:
            return sanitize_filename(clip.GetName(), 48)
        except Exception:
            return "unknown_clip"

    @staticmethod
    def detect_clip_camera_hint(clip):
        if not clip or getattr(clip, "is_photo_album_proxy", False):
            return ""
        try:
            mpi = clip.GetMediaPoolItem() if hasattr(clip, "GetMediaPoolItem") else clip
            if not mpi:
                return ""
            meta = mpi.GetMetadata() or {}
            parts = [
                str(meta.get("Camera Type", "")),
                str(meta.get("Camera Manufacturer", "")),
                str(meta.get("Gamma Notes", "")),
                str(meta.get("Color Space Notes", "")),
            ]
            return " ".join(p for p in parts if p).strip()
        except Exception:
            return ""

    def detect_recommended_camera_profile(self, clip):
        if getattr(clip, "is_photo_album_proxy", False):
            return "Camera / Phone Photo (sRGB)"
        hint = self.detect_clip_camera_hint(clip)
        if hint:
            matched = resolve_camera_label(hint)
            if matched != "Standard / Non-LOG (Rec.709)":
                return matched
        try:
            mpi = clip.GetMediaPoolItem() if (clip and hasattr(clip, "GetMediaPoolItem")) else clip
            if self.is_still_photo_mp_item(mpi):
                return "Camera / Phone Photo (sRGB)"
        except Exception:
            pass
        return "Standard / Non-LOG (Rec.709)"

    @staticmethod
    def _active_template_info(clip, state=None):
        if state and state.get("node_template_id"):
            return resolve_node_template_info(state["node_template_id"])
        if clip and not getattr(clip, "is_photo_album_proxy", False) and hasattr(clip, "GetNodeGraph"):
            try:
                g = clip.GetNodeGraph()
                if g and hasattr(g, "GetNumNodes"):
                    n = int(g.GetNumNodes() or 0)
                    if n >= 8:
                        return resolve_node_template_info(detect_node_template_id_by_count(n))
            except Exception:
                pass
        return resolve_node_template_info(DEFAULT_NODE_TEMPLATE_LABEL)

    @classmethod
    def _role_idx(cls, clip, state, role):
        info = cls._active_template_info(clip, state)
        return info["roles"].get(role, 0)

    def _cache_file_for_clip(self, clip):
        uid = sanitize_filename(self.get_clip_uid(clip), 64)
        return os.path.join(STATE_CACHE_DIR, f"{uid}.json")

    def load_clip_state(self, clip):
        state = make_default_clip_state()
        state["applied_node_count"] = 0
        if not clip:
            return state

        loaded = None
        cache_path = self._cache_file_for_clip(clip)
        if os.path.exists(cache_path):
            try:
                with open(cache_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
            except Exception:
                loaded = None

        if loaded is None:
            try:
                mpi = clip.GetMediaPoolItem() if hasattr(clip, "GetMediaPoolItem") else None
                if mpi and hasattr(mpi, "GetMetadata"):
                    raw = mpi.GetMetadata(METADATA_STATE_KEY)
                    if raw:
                        loaded = json.loads(raw)
            except Exception:
                loaded = None

        if isinstance(loaded, dict):
            for k in list(state.keys()) + ["applied_node_count"]:
                if k in loaded:
                    if k == "hsl" and isinstance(loaded["hsl"], dict):
                        base_hsl = make_default_hsl_dict()
                        for ch_k, ch_v in loaded["hsl"].items():
                            if ch_k in base_hsl and isinstance(ch_v, dict):
                                base_hsl[ch_k].update(ch_v)
                        state["hsl"] = base_hsl
                    else:
                        state[k] = loaded[k]
            state["camera_profile"] = resolve_camera_label(state.get("camera_profile"))
            state["node_template_id"] = resolve_node_template_info(state.get("node_template_id"))["id"]
        else:
            rec_cam = self.detect_recommended_camera_profile(clip)
            state["camera_profile"] = rec_cam
            if rec_cam == "Camera / Phone Photo (sRGB)" or getattr(clip, "is_photo_album_proxy", False):
                state["template_id"] = "photo_album_srgb"

        if not getattr(clip, "is_photo_album_proxy", False):
            lut_idx = self._role_idx(clip, state, "lut")
            live_lut = self.read_node_lut(clip, lut_idx) if lut_idx else ""
            if live_lut:
                state["lut_rel_path"] = live_lut
                if self.lut_catalog:
                    matched = self.lut_catalog.find_by_resolve_lut_value(live_lut)
                    if matched:
                        state["lut_category"] = matched["category"]

            if hasattr(clip, "GetNodeGraph"):
                try:
                    graph = clip.GetNodeGraph()
                    if graph:
                        if not loaded and hasattr(graph, "GetNumNodes"):
                            live_n = int(graph.GetNumNodes() or 0)
                            if live_n in (8, 12, 14, 20):
                                state["node_template_id"] = detect_node_template_id_by_count(live_n)
                        if self._graph_has_cutflow_cst_nodes(graph, state):
                            state["cst_ofx_ready"] = True
                except Exception:
                    pass

        return state

    def save_clip_state(self, clip, state):
        if not clip:
            return
        payload = json.dumps(state, indent=2)
        cache_path = self._cache_file_for_clip(clip)
        try:
            os.makedirs(STATE_CACHE_DIR, exist_ok=True)
            with open(cache_path, "w", encoding="utf-8") as f:
                f.write(payload)
        except Exception:
            pass

        try:
            mpi = clip.GetMediaPoolItem() if hasattr(clip, "GetMediaPoolItem") else None
            if mpi and hasattr(mpi, "SetMetadata"):
                mpi.SetMetadata(METADATA_STATE_KEY, payload)
        except Exception:
            pass

    # --------------------------------------------------------------------------
    # Multi-Template .drx Compilation & Photo Album Full-State Applicator
    # --------------------------------------------------------------------------
    def _writable_dynamic_lut_dir(self):
        for candidate in (INSTALLED_CUTFLOW_DYNAMIC_LUT_DIR, TEMP_DIR):
            try:
                os.makedirs(candidate, exist_ok=True)
                probe = os.path.join(candidate, ".wtest")
                with open(probe, "w", encoding="utf-8") as f:
                    f.write("1")
                os.remove(probe)
                return candidate
            except Exception:
                continue
        return TEMP_DIR

    def _prepare_baked_node_luts_for_drx(self, clip, state, project=None, bake_precision_tone=True):
        """Bake dynamic 17^3 HSL / Tone `.cube` files (if non-neutral) and return `{role: rel_path}`."""
        node_luts = {}
        uid = sanitize_filename(self.get_clip_uid(clip), 24)
        dyn_dir = self._writable_dynamic_lut_dir()
        wrote_dynamic = False

        if not is_hsl_neutral(state) and bool(state.get("hsl_on", True)):
            hsl_cube = os.path.join(dyn_dir, f"N_HSL_{uid}.cube")
            bake_node09_hsl_lut(hsl_cube, state, size=17)
            node_luts["hsl"] = hsl_cube
            wrote_dynamic = True

        if bake_precision_tone and not is_tone_neutral(state) and bool(state.get("tone_on", True)):
            tone_cube = os.path.join(dyn_dir, f"N_Tone_{uid}.cube")
            bake_node10_tone_lut(tone_cube, state, size=17)
            node_luts["tone"] = tone_cube
            wrote_dynamic = True

        if state.get("lut_rel_path") and bool(state.get("lut_on", True)):
            node_luts["lut"] = state["lut_rel_path"]

        if wrote_dynamic and project:
            try:
                project.RefreshLUTList()
                self._lut_list_refreshed = True
            except Exception:
                pass
        return node_luts

    def build_dynamic_drx_for_profile(
        self,
        template_label,
        camera_label,
        state=None,
        node_template_label=None,
        bake_full_state=False,
        node_luts=None,
        bypass_grade=False,
        perf_60fps=False,
    ):
        """Generate a tailored `.drx` file for any of the 4 Node Grade Templates."""
        tmpl_info = resolve_template_info(template_label)
        cam_canon = resolve_camera_label(camera_label)
        node_tmpl = resolve_node_template_info(
            node_template_label or (state.get("node_template_id") if state else DEFAULT_NODE_TEMPLATE_LABEL)
        )
        cam_slug = sanitize_filename(cam_canon, 24)
        suffix = "_live" if bake_full_state else ""
        fname = f"CutFlow_{node_tmpl['id']}_{tmpl_info['id']}__{cam_slug}{suffix}.drx"

        for target_dir in (TEMP_DIR, MASTER_TEMPLATES_DIR, tempfile.gettempdir()):
            try:
                out_path = os.path.join(target_dir, fname)
                build_cutflow_12node_drx(
                    out_path,
                    template_label=template_label,
                    camera_label=cam_canon,
                    state=state,
                    node_template_label=node_tmpl["id"],
                    bake_full_state=bake_full_state,
                    node_luts=node_luts,
                    bypass_grade=bypass_grade,
                    perf_60fps=perf_60fps,
                )
                if os.path.isfile(out_path):
                    return out_path
            except Exception:
                continue
        return os.path.join(MASTER_TEMPLATES_DIR, node_tmpl["file"])

    def _apply_full_state_drx_to_photo_album(
        self,
        project,
        clip,
        state,
        template_label=None,
        camera_label=None,
        node_template_label=None,
        bypass_grade=False,
        perf_60fps=False,
        apply_to_all=False,
        allow_fast_middle_click=True,
    ):
        """Compile a full-state `.drx` and apply it to the active Photo Album via Color Page Gallery."""
        if not project or not clip:
            return False, "No active DaVinci Resolve project or Photo Album."

        tmpl_lbl = resolve_template_label(template_label or state.get("template_id"))
        cam_lbl = resolve_camera_label(camera_label or state.get("camera_profile"))
        node_tmpl = resolve_node_template_info(node_template_label or state.get("node_template_id"))

        node_luts = self._prepare_baked_node_luts_for_drx(clip, state, project=project, bake_precision_tone=True)
        drx_path = self.build_dynamic_drx_for_profile(
            tmpl_lbl,
            cam_lbl,
            state=state,
            node_template_label=node_tmpl["id"],
            bake_full_state=True,
            node_luts=node_luts,
            bypass_grade=bypass_grade,
            perf_60fps=perf_60fps,
        )
        applied_auto, staged_ok, msg = apply_drx_via_gallery_to_photo_album(
            self.resolve,
            project,
            drx_path,
            apply_to_all=apply_to_all,
            allow_fast_middle_click=allow_fast_middle_click,
        )
        self._last_photo_album_notice = msg
        if applied_auto or staged_ok:
            state["cst_ofx_ready"] = True
            state["node_template_id"] = node_tmpl["id"]
            state["applied_node_count"] = int(node_tmpl["num_nodes"])
            self.save_clip_state(clip, state)
        return (applied_auto or staged_ok), msg

    @classmethod
    def apply_node_labels(cls, clip, state=None):
        """Apply Node Labels via `Graph.SetNodeLabel` when supported (complements embedded F6 labels in `.drx`)."""
        if not clip or getattr(clip, "is_photo_album_proxy", False) or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph or not hasattr(graph, "SetNodeLabel"):
            return False
        tmpl = cls._active_template_info(clip, state)
        labels = tmpl["labels"]
        num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else tmpl["num_nodes"]
        applied = False
        for idx, lbl in labels.items():
            if idx <= num:
                try:
                    if graph.SetNodeLabel(idx, lbl):
                        applied = True
                except Exception:
                    pass
        return applied

    def apply_or_initialize_12node_master(
        self,
        template_label,
        camera_label,
        state,
        node_template_label=None,
        apply_template_fx_defaults=True,
    ):
        """
        1-Click Node Grade Template Setup (8, 12, 14, or 20-Node PowerGrade):
        - Works seamlessly on BOTH manually created `Photo Albums` (`Sm2MpPhotoAlbumClip`) and
          `Video Timelines` (`Sm2Timeline`)!
        - Syncs the 4 PowerGrade templates into Resolve's `CutFlow PowerGrades` Gallery album.
        - Preserves and re-applies the user's current sliders & Creative LUT non-destructively.
        """
        ctx = self.inspect_media_context()
        project = ctx["project"]
        clip = ctx["clip"]

        if not project:
            return False, "ERROR", "No active DaVinci Resolve project found."

        if not clip:
            return (
                False,
                "ERROR",
                "No active Photo Album or Timeline found. Create/open a Photo Album or Timeline in Media Pool first.",
            )

        self.ensure_gallery_powergrades_populated(project)

        tmpl_canon = resolve_template_label(template_label)
        cam_canon = resolve_camera_label(camera_label)
        tmpl_info = resolve_template_info(tmpl_canon)
        node_tmpl_canon = resolve_node_template_label(node_template_label or state.get("node_template_id"))
        node_tmpl_info = resolve_node_template_info(node_tmpl_canon)

        state["node_template_id"] = node_tmpl_info["id"]
        state["template_id"] = tmpl_info["id"]
        state["camera_profile"] = cam_canon
        if apply_template_fx_defaults:
            for k, val in tmpl_info["fx_defaults"].items():
                state[k] = val

        # --- PATH A: Active Photo Album (`PhotoAlbumVirtualClipProxy`) ---
        if getattr(clip, "is_photo_album_proxy", False):
            ok_alb, alb_msg = self._apply_full_state_drx_to_photo_album(
                project,
                clip,
                state,
                template_label=tmpl_canon,
                camera_label=cam_canon,
                node_template_label=node_tmpl_canon,
                allow_fast_middle_click=False,
            )
            if not ok_alb:
                return False, "ERROR", alb_msg
            if "Middle-click" in alb_msg:
                return True, "WARNING", alb_msg
            return (
                True,
                "SUCCESS",
                f"{node_tmpl_info['num_nodes']}-Node '{node_tmpl_canon}' applied to Photo Album '{clip.GetName()}'.",
            )

        # --- PATH B: Standard Video Timeline (`Sm2Timeline`) ---
        if ctx.get("page") not in ("color", "photo"):
            try:
                self.resolve.OpenPage("color")
            except Exception:
                pass

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            try:
                self.resolve.OpenPage("color")
                graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
            except Exception:
                graph = None
        if not graph:
            return False, "ERROR", "NodeGraph unavailable. Open the clip on the Color Page first."

        drx_path = self.build_dynamic_drx_for_profile(
            tmpl_canon,
            cam_canon,
            state=state,
            node_template_label=node_tmpl_canon,
            bake_full_state=False,
        )
        applied_drx = False
        if os.path.isfile(drx_path) and hasattr(graph, "ApplyGradeFromDRX"):
            try:
                applied_drx = bool(graph.ApplyGradeFromDRX(drx_path, 0))
            except Exception:
                applied_drx = False

        if not applied_drx:
            return (
                False,
                "ERROR",
                f"Failed to apply {node_tmpl_info['num_nodes']}-Node template ({os.path.basename(drx_path)}).",
            )

        state["cst_ofx_ready"] = True
        state["applied_node_count"] = int(node_tmpl_info["num_nodes"])
        self.apply_node_labels(clip, state)
        self.apply_all_unlocked_nodes(
            clip,
            state,
            template_label=tmpl_canon,
            camera_label=cam_canon,
            project=project,
        )
        self.save_clip_state(clip, state)

        clip_title = "Clip"
        try:
            clip_title = clip.GetName() or "Clip"
        except Exception:
            pass

        return (
            True,
            "SUCCESS",
            f"{node_tmpl_info['num_nodes']}-Node labeled template + CST active on '{clip_title}'.",
        )

    # --------------------------------------------------------------------------
    # Dynamic Multi-Template Node Drivers (8, 12, 14, and 20 Nodes)
    # --------------------------------------------------------------------------
    @staticmethod
    def _node_has_ofx_or_dctl(graph, node_idx):
        if not graph or not node_idx or not hasattr(graph, "GetToolsInNode"):
            return False
        try:
            tools = graph.GetToolsInNode(node_idx) or []
            for t in tools:
                tl = str(t).lower()
                if any(k in tl for k in ("transform", "cst", "dctl", "halation", "glow", "vignette", "blur", "noise", "ofx", "resolvefx")):
                    return True
        except Exception:
            pass
        return False

    @classmethod
    def _graph_has_cutflow_cst_nodes(cls, graph, state=None):
        if not graph:
            return False
        tmpl = resolve_node_template_info(state.get("node_template_id") if state else DEFAULT_NODE_TEMPLATE_LABEL)
        in_idx = tmpl["roles"].get("cst_in", 1)
        out_idx = tmpl["roles"].get("cst_out", 11)
        try:
            num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
            if num < max(in_idx, out_idx):
                return False
            if cls._node_has_ofx_or_dctl(graph, in_idx) and cls._node_has_ofx_or_dctl(graph, out_idx):
                return True
            if hasattr(graph, "GetNodeLabel"):
                lbl_in = str(graph.GetNodeLabel(in_idx) or "").strip().upper()
                lbl_out = str(graph.GetNodeLabel(out_idx) or "").strip().upper()
                if "CST" in lbl_in and "CST" in lbl_out:
                    return True
        except Exception:
            pass
        return False

    def _set_graph_lut(self, clip, node_idx, lut_path_or_rel):
        if not clip or not node_idx or getattr(clip, "is_photo_album_proxy", False) or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        try:
            num_nodes = int(graph.GetNumNodes() or 0)
            if num_nodes > 0 and node_idx > num_nodes:
                return False
        except Exception:
            pass

        candidates = []
        if lut_path_or_rel:
            if os.path.isabs(lut_path_or_rel):
                norm_root = os.path.normcase(os.path.abspath(RESOLVE_LUT_ROOT))
                norm_in = os.path.normcase(os.path.abspath(lut_path_or_rel))
                if norm_in.startswith(norm_root + os.sep):
                    rel = os.path.relpath(lut_path_or_rel, RESOLVE_LUT_ROOT)
                    candidates.append(rel.replace("\\", "/"))
                    candidates.append(rel.replace("/", "\\"))
            candidates.append(lut_path_or_rel)
            candidates.append(lut_path_or_rel.replace("\\", "/"))
        else:
            candidates.append("")

        for cand in candidates:
            try:
                if hasattr(graph, "SetLUT") and graph.SetLUT(node_idx, cand):
                    return True
            except Exception:
                pass
            try:
                if hasattr(clip, "SetLUT") and clip.SetLUT(node_idx, cand):
                    return True
            except Exception:
                pass
        return False

    def read_node_lut(self, clip, node_idx):
        if not clip or not node_idx or getattr(clip, "is_photo_album_proxy", False):
            return ""
        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if graph and hasattr(graph, "GetLUT"):
            try:
                num = int(graph.GetNumNodes() or 0)
                if num >= node_idx:
                    val = graph.GetLUT(node_idx)
                    if val:
                        return str(val)
            except Exception:
                pass
        try:
            if hasattr(clip, "GetLUT"):
                val = clip.GetLUT(node_idx)
                if val:
                    return str(val)
        except Exception:
            pass
        return ""

    def apply_node01_and_11_cst(self, clip, template_label, camera_label, state=None, project=None):
        if not clip or getattr(clip, "is_photo_album_proxy", False) or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        in_idx = self._role_idx(clip, state, "cst_in")
        out_idx = self._role_idx(clip, state, "cst_out")
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if not in_idx or not out_idx or num_nodes < max(in_idx, out_idx):
            return

        has_native_ofx_cst = (
            bool(state and state.get("cst_ofx_ready"))
            or self._graph_has_cutflow_cst_nodes(graph, state)
        )
        if has_native_ofx_cst:
            for idx in (in_idx, out_idx):
                try:
                    graph.SetNodeEnabled(idx, True)
                except Exception:
                    pass
                if self.read_node_lut(clip, idx):
                    self._set_graph_lut(clip, idx, "")
            return

        self.ensure_system_luts_ready(project)
        cam_cfg = resolve_camera_info(camera_label)
        tmpl_cfg = resolve_template_info(template_label)
        in_lut_name = cam_cfg.get("in_lut", "")
        out_lut_name = tmpl_cfg.get("out_lut", "CST_Out_DWG_to_Rec709.cube")

        if not self._node_has_ofx_or_dctl(graph, in_idx) and in_lut_name:
            self._set_graph_lut(clip, in_idx, os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, in_lut_name))
            graph.SetNodeEnabled(in_idx, True)
        if not self._node_has_ofx_or_dctl(graph, out_idx) and in_lut_name and out_lut_name:
            self._set_graph_lut(clip, out_idx, os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, out_lut_name))
            graph.SetNodeEnabled(out_idx, True)

    def apply_node03_wb(self, clip, state):
        if not clip or state.get("lock_wb"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return ok
        idx = self._role_idx(clip, state, "wb")
        if not idx or not hasattr(clip, "SetCDL"):
            return False
        temp_n = float(state.get("temp", 0.0)) / 4000.0
        tint_n = float(state.get("tint", 0.0)) / 100.0
        r_s = max(0.05, 1.0 + temp_n * 0.45 + tint_n * 0.16)
        g_s = max(0.05, 1.0 - tint_n * 0.30)
        b_s = max(0.05, 1.0 - temp_n * 0.45 + tint_n * 0.16)
        lum_preserve = 0.274 * r_s + 0.673 * g_s + 0.053 * b_s
        if lum_preserve > 0.05:
            r_s /= lum_preserve
            g_s /= lum_preserve
            b_s /= lum_preserve

        return bool(clip.SetCDL({
            "NodeIndex": str(idx),
            "Slope": f"{r_s:.5f} {g_s:.5f} {b_s:.5f}",
            "Offset": "0.00000 0.00000 0.00000",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": "1.00000",
        }))

    def apply_node04_exposure(self, clip, state):
        if not clip or state.get("lock_exp"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return ok
        idx = self._role_idx(clip, state, "exposure")
        if not idx or not hasattr(clip, "SetCDL"):
            return False
        ev = float(state.get("exposure", 0.0))
        off = float(state.get("offset", 0.0))
        gain = max(0.02, math.pow(2.0, ev * 0.38))

        return bool(clip.SetCDL({
            "NodeIndex": str(idx),
            "Slope": f"{gain:.5f} {gain:.5f} {gain:.5f}",
            "Offset": f"{off:.5f} {off:.5f} {off:.5f}",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": "1.00000",
        }))

    def apply_node05_contrast(self, clip, state):
        if not clip or state.get("lock_con"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return ok
        idx = self._role_idx(clip, state, "contrast")
        if not idx or not hasattr(clip, "SetCDL"):
            return False
        con = max(0.05, float(state.get("contrast", 1.000)))
        piv = max(0.08, min(0.90, float(state.get("pivot", 0.336))))

        pwr = max(0.25, min(3.0, 1.0 / max(0.30, con))) if con >= 1.0 else (1.0 + (1.0 - con) * 0.85)
        target_pre = math.pow(piv, 1.0 / pwr)
        slope = max(0.10, 0.5 * (con + target_pre / piv))
        offset = target_pre - piv * slope
        if abs(con - 1.0) < 1e-4:
            slope, offset, pwr = 1.0, 0.0, 1.0

        return bool(clip.SetCDL({
            "NodeIndex": str(idx),
            "Slope": f"{slope:.5f} {slope:.5f} {slope:.5f}",
            "Offset": f"{offset:.5f} {offset:.5f} {offset:.5f}",
            "Power": f"{pwr:.5f} {pwr:.5f} {pwr:.5f}",
            "Saturation": "1.00000",
        }))

    def apply_node06_saturation(self, clip, state):
        if not clip or state.get("lock_sat"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return ok
        idx = self._role_idx(clip, state, "saturation")
        if not idx or not hasattr(clip, "SetCDL"):
            return False
        sat_ui = max(0.0, min(100.0, float(state.get("saturation", 50.00))))
        cdl_sat = sat_ui / 50.0

        return bool(clip.SetCDL({
            "NodeIndex": str(idx),
            "Slope": "1.00000 1.00000 1.00000",
            "Offset": "0.00000 0.00000 0.00000",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": f"{cdl_sat:.5f}",
        }))

    def apply_node07_08_postfx_fallbacks(self, clip, state=None, project=None):
        if not clip or getattr(clip, "is_photo_album_proxy", False) or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        if (state and state.get("cst_ofx_ready")) or self._graph_has_cutflow_cst_nodes(graph, state):
            return

        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        self.ensure_system_luts_ready(project)

        hal_idx = self._role_idx(clip, state, "halation")
        glow_idx = self._role_idx(clip, state, "glow")
        if hal_idx and num_nodes >= hal_idx and not self._node_has_ofx_or_dctl(graph, hal_idx):
            hal_lut = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, "FX_07_Halation_WarmShoulder.cube")
            if os.path.exists(hal_lut) and not self.read_node_lut(clip, hal_idx):
                self._set_graph_lut(clip, hal_idx, hal_lut)
        if glow_idx and num_nodes >= glow_idx and not self._node_has_ofx_or_dctl(graph, glow_idx):
            glow_lut = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, "FX_08_SoftGlow_HighlightLift.cube")
            if os.path.exists(glow_lut) and not self.read_node_lut(clip, glow_idx):
                self._set_graph_lut(clip, glow_idx, glow_lut)

    def apply_node09_hsl(self, clip, state, project=None):
        if not clip or state.get("lock_hsl"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(project or clip.project, clip, state)
            return ok
        hsl_idx = self._role_idx(clip, state, "hsl")
        if not hsl_idx or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < hsl_idx:
            return False

        if is_hsl_neutral(state):
            self._set_graph_lut(clip, hsl_idx, "")
            return True

        uid = sanitize_filename(self.get_clip_uid(clip), 24)
        dyn_dir = self._writable_dynamic_lut_dir()
        out_cube = os.path.join(dyn_dir, f"N_HSL_{uid}.cube")
        bake_node09_hsl_lut(out_cube, state, size=17)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        graph.SetNodeEnabled(hsl_idx, bool(state.get("hsl_on", True)))
        return self._set_graph_lut(clip, hsl_idx, out_cube)

    def apply_node10_tone_live_cdl(self, clip, state):
        if not clip or state.get("lock_tone"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return ok
        tone_idx = self._role_idx(clip, state, "tone")
        if not tone_idx or not hasattr(clip, "SetCDL"):
            return False
        if self.read_node_lut(clip, tone_idx):
            self._set_graph_lut(clip, tone_idx, "")

        hi = float(state.get("highlights", 0.0)) / 100.0
        sh = float(state.get("shadows", 0.0)) / 100.0
        wh = float(state.get("whites", 0.0)) / 100.0
        bl = float(state.get("blacks", 0.0)) / 100.0
        vib = float(state.get("vibrance", 0.0)) / 100.0

        slope = max(0.25, 1.0 + wh * 0.28 + hi * 0.18)
        offset = bl * 0.055 + sh * 0.020
        power = max(0.35, min(2.40, 1.0 - sh * 0.32 + hi * 0.10))
        sat = max(0.0, 1.0 + vib * 0.45)

        return bool(clip.SetCDL({
            "NodeIndex": str(tone_idx),
            "Slope": f"{slope:.5f} {slope:.5f} {slope:.5f}",
            "Offset": f"{offset:.5f} {offset:.5f} {offset:.5f}",
            "Power": f"{power:.5f} {power:.5f} {power:.5f}",
            "Saturation": f"{sat:.5f}",
        }))

    def bake_and_apply_node10_precision_lut(self, clip, state, project=None):
        if not clip or state.get("lock_tone"):
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            ok, _ = self._apply_full_state_drx_to_photo_album(project or clip.project, clip, state)
            return ok
        tone_idx = self._role_idx(clip, state, "tone")
        if not tone_idx or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < tone_idx:
            return False

        if hasattr(clip, "SetCDL"):
            clip.SetCDL({
                "NodeIndex": str(tone_idx),
                "Slope": "1.00000 1.00000 1.00000",
                "Offset": "0.00000 0.00000 0.00000",
                "Power": "1.00000 1.00000 1.00000",
                "Saturation": "1.00000",
            })

        if is_tone_neutral(state):
            self._set_graph_lut(clip, tone_idx, "")
            return True

        uid = sanitize_filename(self.get_clip_uid(clip), 24)
        dyn_dir = self._writable_dynamic_lut_dir()
        out_cube = os.path.join(dyn_dir, f"N_Tone_{uid}.cube")
        bake_node10_tone_lut(out_cube, state, size=17)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        graph.SetNodeEnabled(tone_idx, bool(state.get("tone_on", True)))
        return self._set_graph_lut(clip, tone_idx, out_cube)

    def apply_node_toggles(self, clip, state):
        if not clip:
            return
        if getattr(clip, "is_photo_album_proxy", False):
            self._apply_full_state_drx_to_photo_album(clip.project, clip, state)
            return
        if not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        tmpl = self._active_template_info(clip, state)
        roles = tmpl["roles"]
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else tmpl["num_nodes"]

        role_enable_map = {
            "cst_in": True,
            "nr": bool(state.get("nr_on", False)),
            "wb": True,
            "exposure": True,
            "contrast": True,
            "saturation": True,
            "tone": bool(state.get("tone_on", True)),
            "hsl": bool(state.get("hsl_on", True)),
            "color_corr": True,
            "masking": True,
            "halation": bool(state.get("halation_on", False)),
            "glow": bool(state.get("glow_on", False)),
            "custom_fx": True,
            "fx_mixer_1": True,
            "vignette": bool(state.get("vignette_on", False)),
            "radial_blur": False,
            "blur": bool(state.get("blur_on", False)),
            "fx_mixer_2": True,
            "cst_out": True,
            "lut": bool(state.get("lut_on", True)),
        }
        for role_name, enabled in role_enable_map.items():
            idx = roles.get(role_name)
            if idx and idx <= num_nodes:
                try:
                    graph.SetNodeEnabled(idx, enabled)
                except Exception:
                    pass

    def set_before_after_bypass(self, clip, state, bypass_grade=False):
        """
        Before / After Live Compare Toggle:
        - `bypass_grade=True` (BEFORE): Disables grading & LUT nodes while keeping `CST IN` and `CST OUT`
          active so LOG/camera footage stays properly color-space normalized.
        - `bypass_grade=False` (AFTER): Restores all grading nodes according to `state`.
        """
        if not clip:
            return False
        if getattr(clip, "is_photo_album_proxy", False):
            if not state.get("cst_ofx_ready"):
                return False
            ok, _ = self._apply_full_state_drx_to_photo_album(
                clip.project, clip, state, bypass_grade=bypass_grade
            )
            return ok

        if not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes <= 0:
            return False

        if not bypass_grade:
            self.apply_node_toggles(clip, state)
            return True

        in_idx = self._role_idx(clip, state, "cst_in")
        out_idx = self._role_idx(clip, state, "cst_out")
        if out_idx and num_nodes >= out_idx:
            for idx in range(1, num_nodes + 1):
                keep_on = idx in (in_idx, out_idx)
                try:
                    graph.SetNodeEnabled(idx, keep_on)
                except Exception:
                    pass
        else:
            for idx in range(1, num_nodes + 1):
                try:
                    graph.SetNodeEnabled(idx, False)
                except Exception:
                    pass
        return True

    def _record_lut_rel_path_in_state(self, state, lut_path_or_rel):
        if state is None:
            return
        if lut_path_or_rel:
            norm_root = os.path.normcase(os.path.abspath(RESOLVE_LUT_ROOT))
            norm_in = os.path.normcase(os.path.abspath(lut_path_or_rel))
            if os.path.isabs(lut_path_or_rel) and norm_in.startswith(norm_root + os.sep):
                state["lut_rel_path"] = os.path.relpath(lut_path_or_rel, RESOLVE_LUT_ROOT).replace("\\", "/")
            elif self.lut_catalog:
                matched = self.lut_catalog.find_by_resolve_lut_value(lut_path_or_rel)
                state["lut_rel_path"] = matched["resolve_rel_path"] if matched else lut_path_or_rel
            else:
                state["lut_rel_path"] = lut_path_or_rel
        else:
            state["lut_rel_path"] = ""

    def apply_node12_lut(self, clip, lut_path_or_rel, state=None, project=None):
        """Apply or clear the Creative 3D `.cube` LUT on the active template's `lut` node."""
        if not clip:
            return False
        if state and state.get("lock_lut"):
            return False

        if getattr(clip, "is_photo_album_proxy", False):
            self._record_lut_rel_path_in_state(state, lut_path_or_rel)
            ok, _ = self._apply_full_state_drx_to_photo_album(project or clip.project, clip, state)
            return ok

        lut_idx = self._role_idx(clip, state, "lut")
        if not lut_idx:
            return False

        ok = self._set_graph_lut(clip, lut_idx, lut_path_or_rel)
        if not ok and project:
            try:
                project.RefreshLUTList()
                self._lut_list_refreshed = True
            except Exception:
                pass
            ok = self._set_graph_lut(clip, lut_idx, lut_path_or_rel)

        if ok and state is not None:
            self._record_lut_rel_path_in_state(state, lut_path_or_rel)
        return ok

    def apply_all_unlocked_nodes(
        self,
        clip,
        state,
        template_label=None,
        camera_label=None,
        project=None,
        bake_precision_tone=False,
    ):
        if not clip:
            return
        if getattr(clip, "is_photo_album_proxy", False):
            self._apply_full_state_drx_to_photo_album(
                project or clip.project,
                clip,
                state,
                template_label=template_label,
                camera_label=camera_label,
            )
            return

        if template_label and camera_label:
            self.apply_node01_and_11_cst(clip, template_label, camera_label, state=state, project=project)
        self.apply_node07_08_postfx_fallbacks(clip, state=state, project=project)
        self.apply_node03_wb(clip, state)
        self.apply_node04_exposure(clip, state)
        self.apply_node05_contrast(clip, state)
        self.apply_node06_saturation(clip, state)
        self.apply_node09_hsl(clip, state, project=project)
        if bake_precision_tone and not is_tone_neutral(state):
            self.bake_and_apply_node10_precision_lut(clip, state, project=project)
        else:
            self.apply_node10_tone_live_cdl(clip, state)
        self.apply_node_toggles(clip, state)
        if not state.get("lock_lut") and state.get("lut_rel_path"):
            self.apply_node12_lut(clip, state["lut_rel_path"], state, project=project)

    def inspect_12node_diagnostics(self, clip):
        if not clip:
            return ["(No active Photo Album or Timeline clip detected)"]

        state = self.load_clip_state(clip)
        tmpl = self._active_template_info(clip, state)
        expected = int(tmpl["num_nodes"])
        labels_map = tmpl["labels"]
        idx_to_role = {idx: r_key for r_key, idx in tmpl["roles"].items()}

        if getattr(clip, "is_photo_album_proxy", False):
            applied_n = int(state.get("applied_node_count", 0)) if state.get("cst_ofx_ready") else 0
            lines = [
                f"Active Target   : Photo Album '{clip.GetName()}'",
                f"Template Status : {applied_n} / {expected} Nodes ({resolve_node_template_label(tmpl['id'])})",
            ]
            for idx in range(1, expected + 1):
                role_key = idx_to_role.get(idx, "")
                lbl = labels_map.get(idx) or "PARALLEL MIXER"
                hint = NODE_PARAM_HINTS.get(role_key, NODE_PARAM_HINTS.get("mixer", ""))
                lut_note = ""
                if role_key == "lut" and state.get("lut_rel_path"):
                    lut_note = f" | LUT: {os.path.basename(state['lut_rel_path'])}"
                lines.append(f"#{idx:02d} [{lbl}] -> {hint}{lut_note}")
            if applied_n < expected:
                lines.append("! Click 'Apply Node Template + CST' in Tab 1 to build this grade on the active photo.")
            return lines

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            return ["(NodeGraph unavailable - switch to the Color Page)"]
        num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        lines = [
            f"Active Clip     : '{clip.GetName()}' ({num} / {expected} Nodes - {resolve_node_template_label(tmpl['id'])})"
        ]
        for idx in range(1, min(num, expected) + 1):
            live_lbl = ""
            if hasattr(graph, "GetNodeLabel"):
                try:
                    live_lbl = str(graph.GetNodeLabel(idx) or "").strip()
                except Exception:
                    live_lbl = ""
            role_key = idx_to_role.get(idx, "")
            role_lbl = live_lbl or labels_map.get(idx) or "PARALLEL MIXER"
            hint = NODE_PARAM_HINTS.get(role_key, NODE_PARAM_HINTS.get("mixer", ""))
            lut = self.read_node_lut(clip, idx)
            lut_note = f" | LUT: {os.path.basename(lut)}" if lut else ""
            lines.append(f"#{idx:02d} [{role_lbl}] -> {hint}{lut_note}")
        if num < expected:
            lines.append(f"! Click 'Apply Node Template + CST' in Tab 1 to apply all {expected} labeled nodes.")
        return lines

    # --------------------------------------------------------------------------
    # Clean Base Still Capture (Timeline + Photo Album) & Permanent LUT Save
    # --------------------------------------------------------------------------
    def export_clean_source_still(self, project, clip, out_png_path):
        """
        Capture the clean camera-normalized base frame (only `CST IN` and `CST OUT` active)
        for Reference Color Match on BOTH Video Timelines and Photo Albums!
        """
        if not project or not clip:
            return False

        state = self.load_clip_state(clip)
        if os.path.exists(out_png_path):
            try:
                os.remove(out_png_path)
            except OSError:
                pass

        if getattr(clip, "is_photo_album_proxy", False):
            # Temporarily stage CST-only `.drx` (`bypass_grade=True`) so exported frame is clean camera-normalized
            if state.get("cst_ofx_ready"):
                self._apply_full_state_drx_to_photo_album(project, clip, state, bypass_grade=True)
            try:
                project.ExportCurrentFrameAsStill(out_png_path)
            except Exception:
                pass
            return os.path.exists(out_png_path)

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        num = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0
        if graph and num > 0:
            self.set_before_after_bypass(clip, state, bypass_grade=True)

        try:
            project.ExportCurrentFrameAsStill(out_png_path)
        finally:
            if graph and num > 0:
                self.set_before_after_bypass(clip, state, bypass_grade=False)

        return os.path.exists(out_png_path)

    def save_permanent_lut(self, project, src_cube_path, custom_name):
        """Save a `.cube` LUT permanently using `CutFlow_xxxxxx.cube` naming in `My Custom LUTs`."""
        if not src_cube_path or not os.path.exists(src_cube_path):
            return False, "Apply a LUT or run Match Reference Color first."

        cutflow_fname = format_cutflow_lut_filename(custom_name or "Custom")
        cutflow_stem = os.path.splitext(cutflow_fname)[0]

        try:
            with open(src_cube_path, "r", encoding="utf-8", errors="ignore") as f:
                raw_lines = f.readlines()
        except Exception as exc:
            return False, f"Failed to read source LUT file: {exc}"

        out_lines = []
        replaced_title = False
        for line in raw_lines:
            if not replaced_title and line.strip().upper().startswith("TITLE"):
                out_lines.append(f'TITLE "{cutflow_stem}"\n')
                replaced_title = True
            else:
                out_lines.append(line)
        if not replaced_title:
            out_lines.insert(0, f'TITLE "{cutflow_stem}"\n')

        target_dir = INSTALLED_CUTFLOW_COPY_DIR
        dest = os.path.join(target_dir, cutflow_fname)
        try:
            os.makedirs(target_dir, exist_ok=True)
            with open(dest, "w", encoding="utf-8", newline="\n") as f:
                f.writelines(out_lines)
        except OSError:
            target_dir = USER_CUSTOM_LUTS_DIR
            os.makedirs(target_dir, exist_ok=True)
            dest = os.path.join(target_dir, cutflow_fname)
            with open(dest, "w", encoding="utf-8", newline="\n") as f:
                f.writelines(out_lines)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        if self.lut_catalog:
            try:
                self.lut_catalog.refresh()
            except Exception:
                pass

        return True, f"Saved custom LUT '{cutflow_fname}' ({target_dir})."

    # --------------------------------------------------------------------------
    # Global 60fps Performance Mode & Batch Sync (Timeline + Photo Album!)
    # --------------------------------------------------------------------------
    def _iter_container_gradeable_items(self, container, scope="All", src_uid=None, src_cam=None):
        if not container or getattr(container, "is_photo_album_proxy", False):
            return []
        targets = []
        if hasattr(container, "GetTrackCount"):
            v_tracks = int(container.GetTrackCount("video") or 0)
            for t_idx in range(1, v_tracks + 1):
                if scope == "Track 1 Only" and t_idx != 1:
                    continue
                for c in (container.GetItemListInTrack("video", t_idx) or []):
                    if src_uid and self.get_clip_uid(c) == src_uid:
                        continue
                    if scope == "Same Camera Metadata":
                        if not src_cam or self.detect_clip_camera_hint(c) != src_cam:
                            continue
                    elif scope == "Flagged Clips Only":
                        try:
                            if not (c.GetFlagList() or []):
                                continue
                        except Exception:
                            continue
                    targets.append(c)
        return targets

    def set_global_performance_mode(self, container, enable_heavy_fx, active_clip=None, active_state=None):
        if not container:
            return 0
        if getattr(container, "is_photo_album_proxy", False):
            st = active_state or self.load_clip_state(container)
            ok, _ = self._apply_full_state_drx_to_photo_album(
                container.project,
                container,
                st,
                perf_60fps=(not enable_heavy_fx),
            )
            return 1 if ok else 0

        items = self._iter_container_gradeable_items(container, scope="All")
        touched = 0
        for c in items:
            if not hasattr(c, "GetNodeGraph"):
                continue
            graph = c.GetNodeGraph()
            if not graph:
                continue
            st = self.load_clip_state(c)
            tmpl = self._active_template_info(c, st)
            num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else tmpl["num_nodes"]
            if not enable_heavy_fx:
                for n_idx in tmpl["heavy_fx"]:
                    if n_idx <= num:
                        try:
                            graph.SetNodeEnabled(n_idx, False)
                        except Exception:
                            pass
            else:
                self.apply_node_toggles(c, st)
            touched += 1
        return touched

    def selective_sync_clips(
        self,
        project,
        container,
        source_clip,
        source_state,
        template_label,
        camera_label,
        node_template_label=None,
        scope="All",
        sync_master=True,
        sync_wb=False,
        sync_exp=False,
        sync_con=True,
        sync_sat=True,
        sync_tone_hsl=True,
        sync_fx=True,
        sync_lut=True,
    ):
        if not container or not source_clip:
            return 0

        # --- PATH A: Batch Apply to All Photos in Active Photo Album ---
        if getattr(source_clip, "is_photo_album_proxy", False) or getattr(container, "is_photo_album_proxy", False):
            batch_state = json.loads(json.dumps(source_state))
            if not sync_wb:
                batch_state["temp"] = 0.0
                batch_state["tint"] = 0.0
            if not sync_exp:
                batch_state["exposure"] = 0.0
                batch_state["offset"] = 0.0
            if not sync_con:
                batch_state["contrast"] = 1.0
            if not sync_sat:
                batch_state["saturation"] = 50.0
            if not sync_tone_hsl:
                for tk in ("highlights", "shadows", "whites", "blacks", "vibrance"):
                    batch_state[tk] = 0.0
                batch_state["hsl"] = make_default_hsl_dict()
            if not sync_lut:
                batch_state["lut_rel_path"] = ""

            ok, _ = self._apply_full_state_drx_to_photo_album(
                project,
                source_clip,
                batch_state,
                template_label=template_label,
                camera_label=camera_label,
                node_template_label=node_template_label,
                apply_to_all=True,
                allow_fast_middle_click=False,
            )
            return -1 if ok else 0  # -1 signals "Applied to all photos in active Photo Album"

        # --- PATH B: Selective Sync Across Video Timeline Clips ---
        src_uid = self.get_clip_uid(source_clip)
        src_cam = self.detect_clip_camera_hint(source_clip)
        node_tmpl = resolve_node_template_info(node_template_label or source_state.get("node_template_id"))
        drx_path = self.build_dynamic_drx_for_profile(
            template_label,
            camera_label,
            state=source_state,
            node_template_label=node_tmpl["id"],
        )

        targets = self._iter_container_gradeable_items(
            container, scope=scope, src_uid=src_uid, src_cam=src_cam
        )

        synced_count = 0
        for dst in targets:
            dst_state = self.load_clip_state(dst)
            graph = dst.GetNodeGraph() if hasattr(dst, "GetNodeGraph") else None
            if sync_master and graph and os.path.isfile(drx_path):
                num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
                if (
                    num != int(node_tmpl["num_nodes"])
                    or dst_state.get("node_template_id") != node_tmpl["id"]
                    or not dst_state.get("cst_ofx_ready")
                ):
                    if hasattr(graph, "ApplyGradeFromDRX") and graph.ApplyGradeFromDRX(drx_path, 0):
                        dst_state["cst_ofx_ready"] = True
                        dst_state["node_template_id"] = node_tmpl["id"]
                        dst_state["applied_node_count"] = int(node_tmpl["num_nodes"])
                        dst_state["template_id"] = source_state.get("template_id", "full_postprod")
                        dst_state["camera_profile"] = source_state.get("camera_profile", camera_label)
                        self.apply_node_labels(dst, dst_state)
                self.apply_node01_and_11_cst(dst, template_label, camera_label, state=dst_state, project=project)
                self.apply_node07_08_postfx_fallbacks(dst, state=dst_state, project=project)

            if sync_wb and not dst_state.get("lock_wb"):
                dst_state["temp"] = source_state["temp"]
                dst_state["tint"] = source_state["tint"]
                self.apply_node03_wb(dst, dst_state)
            if sync_exp and not dst_state.get("lock_exp"):
                dst_state["exposure"] = source_state["exposure"]
                dst_state["offset"] = source_state["offset"]
                self.apply_node04_exposure(dst, dst_state)
            if sync_con and not dst_state.get("lock_con"):
                dst_state["contrast"] = source_state["contrast"]
                dst_state["pivot"] = source_state["pivot"]
                self.apply_node05_contrast(dst, dst_state)
            if sync_sat and not dst_state.get("lock_sat"):
                dst_state["saturation"] = source_state["saturation"]
                self.apply_node06_saturation(dst, dst_state)
            if sync_tone_hsl:
                if not dst_state.get("lock_tone"):
                    for tk in ("highlights", "shadows", "whites", "blacks", "vibrance"):
                        dst_state[tk] = source_state.get(tk, 0.0)
                    self.apply_node10_tone_live_cdl(dst, dst_state)
                if not dst_state.get("lock_hsl"):
                    dst_state["hsl"] = json.loads(json.dumps(source_state.get("hsl", make_default_hsl_dict())))
                    dst_state["skin_prot"] = source_state.get("skin_prot", 50.0)
                    self.apply_node09_hsl(dst, dst_state, project=project)
            if sync_fx:
                for k in ("nr_on", "halation_on", "glow_on", "vignette_on", "blur_on", "hsl_on", "tone_on", "lut_on"):
                    dst_state[k] = source_state.get(k, dst_state.get(k, False))
                self.apply_node_toggles(dst, dst_state)
            if sync_lut and source_state.get("lut_rel_path") and not dst_state.get("lock_lut"):
                dst_state["lut_category"] = source_state.get("lut_category", "")
                dst_state["lut_rel_path"] = source_state["lut_rel_path"]
                self.apply_node12_lut(dst, dst_state["lut_rel_path"], dst_state, project=project)

            self.save_clip_state(dst, dst_state)
            synced_count += 1

        return synced_count



# ==============================================================================
# MODULE: src/ui/panel_app.py
# ==============================================================================
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.4.0 - Beginner-Friendly Darkroom Console UI (Fusion UIManager)

Upgrades in v1.4.0 (Plan B + PowerGrade CutFlow + Teal English UI + 244 LUTs):
- Plan B Header: Removed the Add Photo Album / Add Timeline creation row; automatically detects
  manually created DaVinci Resolve Photo Albums (`Sm2MpPhotoAlbumClip`) and Video Timelines (`Sm2Timeline`).
- Multi-Level PowerGrade Selector: Choose between 4 labeled Node Grade Templates (`Simple 8-Node`,
  `Standard 12-Node`, `Masking 14-Node`, and `Effect PowerGrade 20-Node Parallel`) with 1-click
  ResolveFX CST IN & CST OUT setup and automatic `CutFlow PowerGrades` Gallery sync.
- Signature Teal (`#00dbc2`) Darkroom Palette (WCAG AAA 10.5:1 ink contrast), 100% English UI,
  `"CopyCat"` label removed, and tall 2-line status footer (`MinimumSize: [0, 44]`) preventing text clipping.
- Full 36-Category / 244-LUT (`Lancea_*.cube`) Catalog + 1-click `Save LUT` (`CutFlow_xxxxxx.cube`).
"""

import os
import sys
import copy
import json
# [Bundled internal import omitted]
# [Bundled internal import omitted]
# [Bundled internal import omitted]
# [Bundled internal import omitted]


# ==============================================================================
# MEASURED TEAL (#00dbc2) DARKROOM QSS TOKENS (WCAG 2.2 AA/AAA VERIFIED)
# ==============================================================================
WINDOW_QSS = f"""
QWidget {{
    background-color: #16171A;
    color: #F3F4F6;
    font-family: 'Segoe UI', 'SF Pro Text', sans-serif;
    font-size: 11px;
}}
QTabBar::tab {{
    background-color: #202227;
    color: #B8BEC9;
    border: 1px solid #5B6372;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    padding: 5px 10px;
    margin-right: 2px;
    font-weight: 600;
}}
QTabBar::tab:hover {{
    background-color: #262930;
    color: #F3F4F6;
}}
QTabBar::tab:selected {{
    background-color: {TEAL_ACCENT_HEX};
    color: #0B1413;
    border-color: {TEAL_ACCENT_HEX};
    font-weight: bold;
}}
QTabBar::tab:focus {{
    border: 1.5px solid #26EBD4;
}}
QLineEdit, QComboBox, QTextEdit {{
    background-color: #202227;
    color: #F3F4F6;
    border: 1px solid #656D7C;
    border-radius: 3px;
    padding: 2px 5px;
}}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {{
    border: 1.5px solid {TEAL_ACCENT_HEX};
    background-color: #262930;
}}
QLineEdit:disabled, QComboBox:disabled {{
    background-color: #1A1C20;
    color: #9AA3B2;
    border-color: #4B5260;
}}
QSlider::groove:horizontal {{
    border: 1px solid #5B6372;
    height: 5px;
    background: #202227;
    border-radius: 2px;
}}
QSlider::sub-page:horizontal {{
    background: {TEAL_ACCENT_HEX};
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: #F3F4F6;
    border: 1.5px solid #0B1413;
    width: 11px;
    margin: -4px 0;
    border-radius: 3px;
}}
QSlider::handle:horizontal:hover, QSlider:focus {{
    background: #26EBD4;
}}
QCheckBox {{
    spacing: 4px;
    color: #F3F4F6;
}}
QCheckBox:focus {{
    color: {TEAL_ACCENT_HEX};
}}
"""

BTN_ACCENT_QSS = (
    f"QPushButton {{ background-color: {TEAL_ACCENT_HEX}; color: #0B1413; border: 1px solid {TEAL_ACCENT_HEX}; "
    "border-radius: 4px; padding: 4px 10px; font-weight: bold; } "
    "QPushButton:hover { background-color: #26EBD4; border-color: #26EBD4; } "
    "QPushButton:pressed { background-color: #00B8A3; border-color: #00B8A3; } "
    "QPushButton:focus { border: 2px solid #F3F4F6; } "
    "QPushButton:disabled { background-color: #1A1C20; color: #9AA3B2; border-color: #4B5260; }"
)

BTN_SURFACE_QSS = (
    "QPushButton { background-color: #262930; color: #F3F4F6; border: 1px solid #656D7C; "
    "border-radius: 4px; padding: 4px 8px; font-weight: 600; } "
    f"QPushButton:hover {{ background-color: #30343D; border-color: {TEAL_ACCENT_HEX}; }} "
    "QPushButton:pressed { background-color: #1D1F24; } "
    f"QPushButton:focus {{ border: 1.5px solid {TEAL_ACCENT_HEX}; }} "
    "QPushButton:disabled { background-color: #1A1C20; color: #9AA3B2; border-color: #4B5260; }"
)

BTN_ACTIVE_TOGGLE_QSS = (
    f"QPushButton {{ background-color: #0D2A27; color: #5EEAD4; border: 1.5px solid {TEAL_ACCENT_HEX}; "
    "border-radius: 4px; padding: 4px 8px; font-weight: bold; } "
    "QPushButton:hover { background-color: #123834; } "
    "QPushButton:focus { border: 2px solid #F3F4F6; }"
)

BTN_MINI_RESET_QSS = (
    "QPushButton { background-color: #202227; color: #B8BEC9; border: 1px solid #656D7C; "
    "border-radius: 3px; padding: 1px 4px; font-weight: bold; font-size: 10px; } "
    f"QPushButton:hover {{ background-color: #30343D; color: #F3F4F6; border-color: {TEAL_ACCENT_HEX}; }} "
    f"QPushButton:focus {{ border: 1.5px solid {TEAL_ACCENT_HEX}; }}"
)

DIVIDER_QSS = "background-color: #2E323B; min-height: 1px; max-height: 1px;"
SECTION_LBL_QSS = "color: #F3F4F6; font-size: 11px; font-weight: bold;"
SECONDARY_LBL_QSS = "color: #B8BEC9; font-size: 11px;"
HINT_LBL_QSS = "color: #9AA3B2; font-size: 10px;"

PILL_STYLES = {
    "READY": f"background-color: #0D2A27; color: #5EEAD4; border: 1px solid {TEAL_ACCENT_HEX}; border-radius: 3px; padding: 1px 6px; font-weight: bold; font-size: 10px;",
    "WARN": "background-color: #29200E; color: #FDE68A; border: 1px solid #F5A524; border-radius: 3px; padding: 1px 6px; font-weight: bold; font-size: 10px;",
    "IDLE": "background-color: #202227; color: #B8BEC9; border: 1px solid #656D7C; border-radius: 3px; padding: 1px 6px; font-weight: 600; font-size: 10px;",
}

ALERT_STYLES = {
    "INFO": "background-color: #1E2025; color: #E5E7EB; border: 1px solid #656D7C; border-radius: 4px; padding: 5px 8px; font-size: 11px;",
    "SUCCESS": f"background-color: #0D2A27; color: #5EEAD4; border: 1px solid {TEAL_ACCENT_HEX}; border-radius: 4px; padding: 5px 8px; font-weight: 600; font-size: 11px;",
    "WARNING": "background-color: #29200E; color: #FDE68A; border: 1px solid #F5A524; border-radius: 4px; padding: 5px 8px; font-weight: 600; font-size: 11px;",
    "ERROR": "background-color: #2D1316; color: #FECACA; border: 1px solid #F87171; border-radius: 4px; padding: 5px 8px; font-weight: 600; font-size: 11px;",
}

ALERT_PREFIX = {
    "INFO": "INFO:",
    "SUCCESS": "READY:",
    "WARNING": "TIP:",
    "ERROR": "CHECK:",
}


class CutFlowPanelApp:
    """CutFlow Studio v1.4.0 Darkroom Console Controller (Plan B + Multi-Template PowerGrades)."""

    def __init__(self, resolve_obj, fusion_obj, bmd_obj):
        ensure_runtime_dirs()
        self.resolve = resolve_obj
        self.fusion = fusion_obj
        self.bmd = bmd_obj
        self.ui = fusion_obj.UIManager
        self.disp = bmd_obj.UIDispatcher(self.ui)

        self.catalog = LutCatalog()
        self.bridge = ResolveBridge(resolve_obj, lut_catalog=self.catalog)
        self.bridge.ensure_default_master_drx_files()

        self.state = make_default_clip_state()
        self._active_clip_uid = "no_clip"
        self.selected_ref_path = ""
        self.last_residual_lut = ""
        self._pre_copy_backups = {}
        self._top_lut_matches = []
        self._cat_keys = []
        self._current_cat_luts = []
        self._perf_60fps_active = False
        self._before_preview_active = False
        self._updating_ui = False

        self.dlg = self._build_window()
        self.itm = self.dlg.GetItems()
        self._populate_initial_data()
        self._bind_events()
        self.refresh_target_context(initial=True)

    # --------------------------------------------------------------------------
    # Reusable Compact UI Builders
    # --------------------------------------------------------------------------
    def _divider(self):
        return self.ui.Label({
            "Text": "",
            "StyleSheet": DIVIDER_QSS,
            "MinimumSize": [0, 1],
            "MaximumSize": [16777215, 1],
            "Weight": 0,
        })

    def _param_row(self, key, label, slider_id, edit_id, reset_id, tooltip=""):
        spec = PARAM_SPECS[key]
        scale = 1.0 / spec["step"]
        s_min = int(round(spec["min"] * scale))
        s_max = int(round(spec["max"] * scale))
        s_def = int(round(spec["default"] * scale))
        txt_def = spec["fmt"].format(spec["default"])
        tip = tooltip or f"{label} ({spec['min']} to {spec['max']}, neutral {txt_def})"

        return self.ui.HGroup({"Weight": 0, "Spacing": 4}, [
            self.ui.Label({
                "Text": label,
                "MinimumSize": [82, 22],
                "MaximumSize": [82, 22],
                "StyleSheet": SECONDARY_LBL_QSS,
                "ToolTip": tip,
                "Weight": 0,
            }),
            self.ui.Slider({
                "ID": slider_id,
                "Minimum": s_min,
                "Maximum": s_max,
                "Value": s_def,
                "MinimumSize": [90, 22],
                "ToolTip": tip,
                "Weight": 1,
            }),
            self.ui.LineEdit({
                "ID": edit_id,
                "Text": txt_def,
                "MinimumSize": [52, 22],
                "MaximumSize": [52, 22],
                "Alignment": {"AlignRight": True},
                "ToolTip": f"Type a value and press Enter ({tip})",
                "Weight": 0,
            }),
            self.ui.Button({
                "ID": reset_id,
                "Text": "R",
                "MinimumSize": [22, 22],
                "MaximumSize": [22, 22],
                "StyleSheet": BTN_MINI_RESET_QSS,
                "ToolTip": f"Reset {label} to {txt_def}",
                "Weight": 0,
            }),
        ])

    def _build_window(self):
        ui = self.ui
        return self.disp.AddWindow(
            {
                "ID": "CutFlowWin",
                "WindowTitle": f"{PLUGIN_NAME} v{PLUGIN_VERSION}",
                "Geometry": [100, 70, 424, 480],
                "MinimumSize": [384, 448],
                "StyleSheet": WINDOW_QSS,
            },
            [
                ui.VGroup({"Spacing": 5}, [
                    # ==========================================================
                    # HEADER: ACTIVE PHOTO ALBUM / TIMELINE + COMPARE + REFRESH
                    # ==========================================================
                    ui.HGroup({"Weight": 0, "Spacing": 5}, [
                        ui.Label({
                            "ID": "LblActiveTarget",
                            "Text": "Target: Open Photo Album or Timeline",
                            "StyleSheet": "color: #F3F4F6; font-weight: bold; font-size: 11px;",
                            "Weight": 1,
                        }),
                        ui.Label({
                            "ID": "BadgeNodes",
                            "Text": "0/12 Nodes",
                            "StyleSheet": PILL_STYLES["WARN"],
                            "ToolTip": "Active CutFlow Node Grade Template status.",
                            "Weight": 0,
                        }),
                        ui.Button({
                            "ID": "BtnBeforeAfter",
                            "Text": "Before/After",
                            "MinimumSize": [80, 24],
                            "StyleSheet": BTN_SURFACE_QSS,
                            "ToolTip": "Compare camera-normalized base image (CST active) vs your full CutFlow grade.",
                            "Weight": 0,
                        }),
                        ui.Button({
                            "ID": "BtnRefreshTarget",
                            "Text": "Refresh",
                            "MinimumSize": [54, 24],
                            "StyleSheet": BTN_SURFACE_QSS,
                            "ToolTip": "Re-detect the active Photo Album or Timeline clip in DaVinci Resolve.",
                            "Weight": 0,
                        }),
                        ui.CheckBox({
                            "ID": "ChkAutoSync",
                            "Text": "Auto",
                            "Checked": True,
                            "ToolTip": "Automatically follow active photo/clip changes across tabs.",
                            "Weight": 0,
                        }),
                    ]),

                    # ==========================================================
                    # 5 BEGINNER-FRIENDLY ENGLISH TABS
                    # ==========================================================
                    ui.TabBar({"ID": "MainTabs", "Weight": 0}),

                    ui.Stack({"ID": "MainStack", "Weight": 1}, [
                        # ======================================================
                        # TAB 0: SETUP (POWERGRADE TEMPLATES, CST & REF MATCH)
                        # ======================================================
                        ui.VGroup({"Spacing": 5}, [
                            ui.Label({
                                "Text": "1. Node Grade Template & Color Space (Auto CST In / Out)",
                                "StyleSheet": SECTION_LBL_QSS,
                                "Weight": 0,
                            }),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "Template",
                                    "MinimumSize": [68, 24],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.ComboBox({
                                    "ID": "CmbNodeTemplate",
                                    "MinimumSize": [170, 24],
                                    "ToolTip": "Choose from 4 labeled CutFlow Node Grade layouts (8-Node Beginner up to 20-Node Parallel PowerGrade).",
                                    "Weight": 1,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "Camera",
                                    "MinimumSize": [68, 24],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.ComboBox({
                                    "ID": "CmbCamera",
                                    "MinimumSize": [170, 24],
                                    "ToolTip": "Source camera profile for native ResolveFX Color Space Transform on CST IN.",
                                    "Weight": 1,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "Output",
                                    "MinimumSize": [68, 24],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.ComboBox({
                                    "ID": "CmbTemplate",
                                    "MinimumSize": [170, 24],
                                    "ToolTip": "Target delivery color space on CST OUT: Video Rec.709, Photo Album sRGB, or Analog Film.",
                                    "Weight": 1,
                                }),
                            ]),
                            ui.Button({
                                "ID": "BtnApplyMaster",
                                "Text": "Apply 12-Node Template + CST",
                                "MinimumSize": [0, 28],
                                "StyleSheet": BTN_ACCENT_QSS,
                                "ToolTip": "1-click apply the selected labeled Node Grade Template with native ResolveFX CST IN & CST OUT.",
                                "Weight": 0,
                            }),

                            self._divider(),

                            ui.Label({
                                "Text": "2. Match Reference Color (Copy Preset)",
                                "StyleSheet": SECTION_LBL_QSS,
                                "Weight": 0,
                            }),
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Button({
                                    "ID": "BtnPickRef",
                                    "Text": "Select Image...",
                                    "MinimumSize": [104, 25],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Pick any reference photo or frame grab (JPG / PNG) whose color look you want to match.",
                                    "Weight": 0,
                                }),
                                ui.Label({
                                    "ID": "LblRefName",
                                    "Text": "No reference image selected",
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 1,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "Mode",
                                    "MinimumSize": [68, 24],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.ComboBox({
                                    "ID": "CmbCopyLutMode",
                                    "MinimumSize": [170, 24],
                                    "ToolTip": "Choose full precision residual LUT or closest match from CutFlow's 244 built-in LUTs.",
                                    "Weight": 1,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "Strength",
                                    "MinimumSize": [68, 24],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.Slider({
                                    "ID": "SldCopyStr",
                                    "Minimum": 10,
                                    "Maximum": 100,
                                    "Value": 85,
                                    "ToolTip": "Color match intensity (80-90% gives the most natural filmic look).",
                                    "Weight": 1,
                                }),
                                ui.LineEdit({
                                    "ID": "EdtCopyStr",
                                    "Text": "85%",
                                    "MinimumSize": [42, 22],
                                    "MaximumSize": [42, 22],
                                    "Alignment": {"AlignRight": True},
                                    "Weight": 0,
                                }),
                                ui.CheckBox({
                                    "ID": "ChkCopySkin",
                                    "Text": "Protect Skin",
                                    "Checked": True,
                                    "ToolTip": "Keep human skin tones natural and protected from extreme color casts.",
                                    "Weight": 0,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Button({
                                    "ID": "BtnRunCopyPreset",
                                    "Text": "Match Reference Color",
                                    "MinimumSize": [140, 28],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Decompose reference colors into editable Primary, Tone, HSL, and LUT nodes.",
                                    "Weight": 1,
                                }),
                                ui.Button({
                                    "ID": "BtnRestoreCopy",
                                    "Text": "Restore",
                                    "Enabled": False,
                                    "MinimumSize": [68, 28],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Restore the photo/clip back to its state before Match Reference Color.",
                                    "Weight": 0,
                                }),
                            ]),
                            ui.Label({
                                "ID": "LblCopyRecipe",
                                "Text": "Tip: After matching a reference, fine-tune any slider in Primary or Color & FX.",
                                "StyleSheet": HINT_LBL_QSS,
                                "WordWrap": True,
                                "Weight": 0,
                            }),
                            ui.VGap(0, 1),
                        ]),

                        # ======================================================
                        # TAB 1: PRIMARY (WHITE BALANCE, EXPOSURE, CONTRAST, SAT)
                        # ======================================================
                        ui.VGroup({"Spacing": 5}, [
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Label({"Text": "Lock:", "StyleSheet": SECONDARY_LBL_QSS, "Weight": 0}),
                                ui.CheckBox({"ID": "ChkLockWB", "Text": "WB", "ToolTip": "Lock WHITE BALANCE node"}),
                                ui.CheckBox({"ID": "ChkLockExp", "Text": "Exp", "ToolTip": "Lock EXPOSURE node"}),
                                ui.CheckBox({"ID": "ChkLockCon", "Text": "Con", "ToolTip": "Lock CONTRAST node"}),
                                ui.CheckBox({"ID": "ChkLockSat", "Text": "Sat", "ToolTip": "Lock SATURATION node"}),
                                ui.HGap(0, 1),
                                ui.Button({
                                    "ID": "BtnResetPrimary",
                                    "Text": "Reset Primary",
                                    "MinimumSize": [92, 23],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Reset all unlocked Primary sliders to neutral.",
                                    "Weight": 0,
                                }),
                            ]),
                            self._divider(),
                            self._param_row("temp", "Temperature", "SldTemp", "EdtTemp", "BtnResTemp",
                                            "WHITE BALANCE node: Left = Cool/Blue, Right = Warm/Amber (neutral 0)"),
                            self._param_row("tint", "Tint", "SldTint", "EdtTint", "BtnResTint",
                                            "WHITE BALANCE node: Left = Green, Right = Magenta (neutral 0)"),
                            self._param_row("exposure", "Exposure", "SldExp", "EdtExp", "BtnResExp",
                                            "EXPOSURE node: Overall brightness in EV stops (neutral +0.00)"),
                            self._param_row("offset", "Black Matte", "SldOff", "EdtOff", "BtnResOff",
                                            "EXPOSURE node: Lift deep blacks for a soft analog matte floor (neutral +0.000)"),
                            self._param_row("contrast", "Contrast", "SldCon", "EdtCon", "BtnResCon",
                                            "CONTRAST node: Filmic contrast around 0.336 DWG mid-gray pivot (neutral 1.000)"),
                            self._param_row("saturation", "Saturation", "SldSat", "EdtSat", "BtnResSat",
                                            "SATURATION node: Color intensity (0 = Monochrome, 50 = Neutral, 100 = Vivid)"),
                            ui.VGap(0, 1),
                        ]),

                        # ======================================================
                        # TAB 2: COLOR & FX (SHADOW/TONE, 8-CH HSL & RESOLVEFX)
                        # ======================================================
                        ui.VGroup({"Spacing": 4}, [
                            ui.TabBar({"ID": "SubTabsToneHsl", "Weight": 0}),
                            ui.Stack({"ID": "SubStackToneHsl", "Weight": 1}, [
                                # --- SUB-PAGE 0: SHADOW & TONE ---
                                ui.VGroup({"Spacing": 4}, [
                                    ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                        ui.CheckBox({"ID": "ChkTone", "Text": "Enable", "Checked": True, "ToolTip": "Enable/disable SHADOW / TONE node."}),
                                        ui.CheckBox({"ID": "ChkLockTone", "Text": "Lock", "ToolTip": "Lock SHADOW / TONE node."}),
                                        ui.HGap(0, 1),
                                        ui.Button({
                                            "ID": "BtnBakeTone10",
                                            "Text": "Refine 4-Zone",
                                            "MinimumSize": [96, 23],
                                            "StyleSheet": BTN_SURFACE_QSS,
                                            "ToolTip": "Bake smooth 4-zone highlight/shadow separation curve onto the SHADOW / TONE node.",
                                            "Weight": 0,
                                        }),
                                        ui.Button({
                                            "ID": "BtnResetTone",
                                            "Text": "Reset",
                                            "MinimumSize": [52, 23],
                                            "StyleSheet": BTN_SURFACE_QSS,
                                            "ToolTip": "Reset all Shadow & Tone sliders to 0.",
                                            "Weight": 0,
                                        }),
                                    ]),
                                    self._param_row("highlights", "Highlights", "SldHi", "EdtHi", "BtnResHi",
                                                    "SHADOW / TONE node: Bright sky and highlight recovery"),
                                    self._param_row("shadows", "Shadows", "SldSh", "EdtSh", "BtnResSh",
                                                    "SHADOW / TONE node: Open or deepen shadow detail"),
                                    self._param_row("whites", "Whites", "SldWh", "EdtWh", "BtnResWh",
                                                    "SHADOW / TONE node: Specular white point"),
                                    self._param_row("blacks", "Blacks", "SldBl", "EdtBl", "BtnResBl",
                                                    "SHADOW / TONE node: Deep black anchor"),
                                    self._param_row("vibrance", "Vibrance", "SldVib", "EdtVib", "BtnResVib",
                                                    "SHADOW / TONE node: Boost muted colors while protecting saturated skin tones"),
                                    ui.VGap(0, 1),
                                ]),

                                # --- SUB-PAGE 1: 8-COLOR HSL (LIVE) ---
                                ui.VGroup({"Spacing": 4}, [
                                    ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                        ui.CheckBox({"ID": "ChkHSL", "Text": "Enable", "Checked": True, "ToolTip": "Enable/disable HSL node.", "Weight": 0}),
                                        ui.CheckBox({"ID": "ChkLockHSL", "Text": "Lock", "ToolTip": "Lock HSL node.", "Weight": 0}),
                                        ui.ComboBox({
                                            "ID": "CmbHslChannel",
                                            "MinimumSize": [110, 23],
                                            "ToolTip": "Select one of the 8 color ranges to adjust live.",
                                            "Weight": 1,
                                        }),
                                        ui.Button({
                                            "ID": "BtnResetAllHSL",
                                            "Text": "Reset",
                                            "MinimumSize": [50, 23],
                                            "StyleSheet": BTN_SURFACE_QSS,
                                            "ToolTip": "Reset all 8 HSL color channels to neutral.",
                                            "Weight": 0,
                                        }),
                                    ]),
                                    self._param_row("hsl_hue", "Hue Shift", "SldHslH", "EdtHslH", "BtnResHslH",
                                                    "HSL node: Rotate hue of the selected color channel (e.g. Blue -> Teal)"),
                                    self._param_row("hsl_sat", "Saturation", "SldHslS", "EdtHslS", "BtnResHslS",
                                                    "HSL node: Increase or mute saturation of the selected color channel"),
                                    self._param_row("hsl_lum", "Luminance", "SldHslL", "EdtHslL", "BtnResHslL",
                                                    "HSL node: Brighten or darken the selected color channel"),
                                    self._param_row("skin_prot", "Skin Shield", "SldSkinProt", "EdtSkinProt", "BtnResSkinProt",
                                                    "HSL node: Human skin tone protection percentage (0-100%)"),
                                    ui.Label({
                                        "Text": "8-Color HSL changes apply live automatically to the HSL node.",
                                        "StyleSheet": HINT_LBL_QSS,
                                        "Weight": 0,
                                    }),
                                    ui.VGap(0, 1),
                                ]),
                            ]),

                            self._divider(),
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.CheckBox({"ID": "ChkNR", "Text": "Denoise", "ToolTip": "Spatial Noise Reduction on DENOISE node."}),
                                ui.CheckBox({"ID": "ChkHalation", "Text": "Halation", "ToolTip": "ResolveFX Film Halation on HALATION node."}),
                                ui.CheckBox({"ID": "ChkGlow", "Text": "Glow", "ToolTip": "ResolveFX Soft Glow on GLOW node."}),
                                ui.CheckBox({"ID": "ChkVignette", "Text": "Vignette", "ToolTip": "ResolveFX Vignette (14-Node & 20-Node templates)."}),
                                ui.CheckBox({"ID": "ChkBlur", "Text": "Blur", "ToolTip": "ResolveFX Blur / Lens Blur (14-Node & 20-Node templates)."}),
                                ui.HGap(0, 1),
                                ui.Button({
                                    "ID": "BtnToggle60fps",
                                    "Text": "60fps: OFF",
                                    "MinimumSize": [68, 23],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Temporarily bypass heavy FX nodes for smooth 60fps playback.",
                                    "Weight": 0,
                                }),
                            ]),
                        ]),

                        # ======================================================
                        # TAB 3: LUT (36 CATEGORIES / 244 LUTs + SAVE CUSTOM LUT)
                        # ======================================================
                        ui.VGroup({"Spacing": 6}, [
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Label({
                                    "ID": "LblActiveLut",
                                    "Text": "Active LUT: (None)",
                                    "StyleSheet": SECTION_LBL_QSS,
                                    "Weight": 1,
                                }),
                                ui.CheckBox({
                                    "ID": "ChkLutOn",
                                    "Text": "Enable",
                                    "Checked": True,
                                    "ToolTip": "Enable or bypass the Creative LUT node.",
                                    "Weight": 0,
                                }),
                                ui.CheckBox({
                                    "ID": "ChkLockLut",
                                    "Text": "Lock",
                                    "ToolTip": "Lock LUT node so Reference Match or Batch Apply keeps this LUT.",
                                    "Weight": 0,
                                }),
                                ui.Button({
                                    "ID": "BtnClearNode12",
                                    "Text": "Clear",
                                    "MinimumSize": [50, 23],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Clear the LUT from the Creative LUT node.",
                                    "Weight": 0,
                                }),
                            ]),

                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "Category",
                                    "MinimumSize": [64, 25],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.ComboBox({
                                    "ID": "CmbLutCat",
                                    "MinimumSize": [170, 25],
                                    "ToolTip": "Browse all 36 built-in CutFlow LUT categories (244 LUTs) plus My Custom LUTs.",
                                    "Weight": 1,
                                }),
                            ]),

                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "LUT Pack",
                                    "MinimumSize": [64, 25],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.ComboBox({
                                    "ID": "CmbLutItem",
                                    "MinimumSize": [170, 25],
                                    "ToolTip": "Pick any LUT to preview and apply live on the LUT node.",
                                    "Weight": 1,
                                }),
                            ]),

                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Button({
                                    "ID": "BtnPrevLut",
                                    "Text": "< Previous",
                                    "MinimumSize": [84, 28],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Preview previous LUT in this category.",
                                    "Weight": 0,
                                }),
                                ui.Button({
                                    "ID": "BtnApplyLut",
                                    "Text": "Apply LUT",
                                    "MinimumSize": [110, 28],
                                    "StyleSheet": BTN_ACCENT_QSS,
                                    "ToolTip": "Apply the selected 3D LUT onto the LUT node.",
                                    "Weight": 1,
                                }),
                                ui.Button({
                                    "ID": "BtnNextLut",
                                    "Text": "Next >",
                                    "MinimumSize": [84, 28],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Preview next LUT in this category.",
                                    "Weight": 0,
                                }),
                            ]),

                            self._divider(),

                            ui.Label({
                                "Text": "Top Closest LUT Matches (from Reference Match):",
                                "StyleSheet": SECONDARY_LBL_QSS,
                                "Weight": 0,
                            }),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Button({
                                    "ID": "BtnMatch1",
                                    "Text": "#1 (None)",
                                    "Enabled": False,
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Top #1 closest CutFlow LUT match.",
                                }),
                                ui.Button({
                                    "ID": "BtnMatch2",
                                    "Text": "#2 -",
                                    "Enabled": False,
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Top #2 closest CutFlow LUT match.",
                                }),
                                ui.Button({
                                    "ID": "BtnMatch3",
                                    "Text": "#3 -",
                                    "Enabled": False,
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Top #3 closest CutFlow LUT match.",
                                }),
                            ]),

                            self._divider(),

                            ui.Label({
                                "Text": "Save Current Grade as New LUT (CutFlow_xxxxxx.cube):",
                                "StyleSheet": SECONDARY_LBL_QSS,
                                "Weight": 0,
                            }),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.LineEdit({
                                    "ID": "EdtPermLutName",
                                    "PlaceholderText": "Type look name (e.g. Golden_Sunset)...",
                                    "MinimumSize": [140, 25],
                                    "ToolTip": "Saved automatically as CutFlow_YourName.cube inside My Custom LUTs.",
                                    "Weight": 1,
                                }),
                                ui.Button({
                                    "ID": "BtnSavePermLut",
                                    "Text": "Save LUT",
                                    "MinimumSize": [84, 25],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Bake your active Primary + HSL + Tone + LUT look into a reusable 33x33x33 .cube file.",
                                    "Weight": 0,
                                }),
                            ]),
                            ui.VGap(0, 1),
                        ]),

                        # ======================================================
                        # TAB 4: BATCH SYNC, PRESETS & NODE DIAGNOSTICS
                        # ======================================================
                        ui.VGroup({"Spacing": 4}, [
                            ui.Label({
                                "Text": "Batch Copy Grade Across Photo Album or Timeline",
                                "StyleSheet": SECTION_LBL_QSS,
                                "Weight": 0,
                            }),
                            ui.CheckBox({
                                "ID": "ChkSyncMaster",
                                "Text": "Auto-apply Node Template + CST to target photos/clips",
                                "Checked": True,
                                "Weight": 0,
                            }),
                            ui.CheckBox({
                                "ID": "ChkSyncLight",
                                "Text": "Include White Balance & Exposure",
                                "Checked": False,
                                "ToolTip": "Enable when all shots share identical lighting conditions.",
                                "Weight": 0,
                            }),
                            ui.CheckBox({
                                "ID": "ChkSyncStyle",
                                "Text": "Include Look & LUT (Contrast, Tone, HSL, FX, LUT)",
                                "Checked": True,
                                "Weight": 0,
                            }),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.ComboBox({"ID": "CmbSyncScope", "MinimumSize": [150, 25], "Weight": 1}),
                                ui.Button({
                                    "ID": "BtnRunSync",
                                    "Text": "Apply to All",
                                    "MinimumSize": [104, 25],
                                    "StyleSheet": BTN_ACCENT_QSS,
                                    "ToolTip": "Copy the active grade to all photos in the Photo Album or matching clips in the Timeline.",
                                    "Weight": 0,
                                }),
                            ]),

                            self._divider(),
                            ui.Label({"Text": "Save / Load CutFlow Presets", "StyleSheet": SECTION_LBL_QSS, "Weight": 0}),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.ComboBox({"ID": "CmbSavedPresets", "MinimumSize": [130, 24], "Weight": 1}),
                                ui.Button({"ID": "BtnLoadPreset", "Text": "Load", "MinimumSize": [52, 24], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                                ui.Button({"ID": "BtnDeletePreset", "Text": "Delete", "MinimumSize": [54, 24], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.LineEdit({"ID": "EdtPresetName", "PlaceholderText": "New preset name...", "MinimumSize": [130, 24], "Weight": 1}),
                                ui.Button({"ID": "BtnSavePreset", "Text": "Save", "MinimumSize": [72, 24], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                            ]),

                            self._divider(),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({"Text": "Active Node Graph Inspector", "StyleSheet": SECTION_LBL_QSS, "Weight": 1}),
                                ui.Button({"ID": "BtnRunDiag", "Text": "Inspect", "MinimumSize": [68, 22], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                            ]),
                            ui.TextEdit({
                                "ID": "TxtDiag",
                                "ReadOnly": True,
                                "MinimumSize": [0, 66],
                                "StyleSheet": "font-family: 'Consolas', 'Courier New', monospace; font-size: 10px; background-color: #202227; color: #F3F4F6;",
                                "Weight": 1,
                            }),
                        ]),
                    ]),

                    # ==========================================================
                    # PERSISTENT 2-LINE STATUS FOOTER (NO CLIPPING!)
                    # ==========================================================
                    ui.Label({
                        "ID": "LblAlertBanner",
                        "Text": "INFO: Open your Photo Album or Timeline on the Color Page, choose a Node Template, and click Apply.",
                        "StyleSheet": ALERT_STYLES["INFO"],
                        "WordWrap": True,
                        "Alignment": {"AlignLeft": True, "AlignVCenter": True},
                        "MinimumSize": [0, 44],
                        "MaximumSize": [16777215, 52],
                        "Weight": 0,
                    }),
                ])
            ],
        )

    # --------------------------------------------------------------------------
    # Semantic Status Footer Helper
    # --------------------------------------------------------------------------
    def notify(self, level, message):
        lvl = (level or "INFO").upper()
        if lvl not in ALERT_STYLES:
            lvl = "INFO"
        self.itm["LblAlertBanner"].StyleSheet = ALERT_STYLES[lvl]
        self.itm["LblAlertBanner"].Text = f"{ALERT_PREFIX[lvl]} {message}"

    # --------------------------------------------------------------------------
    # Initial Data Population
    # --------------------------------------------------------------------------
    def _populate_initial_data(self):
        itm = self.itm
        self._updating_ui = True
        try:
            itm["MainTabs"].AddTab("Setup")
            itm["MainTabs"].AddTab("Primary")
            itm["MainTabs"].AddTab("Color & FX")
            itm["MainTabs"].AddTab("LUT")
            itm["MainTabs"].AddTab("Batch")
            itm["MainStack"].CurrentIndex = 0

            itm["SubTabsToneHsl"].AddTab("Shadow & Tone")
            itm["SubTabsToneHsl"].AddTab("8-Color HSL")
            itm["SubStackToneHsl"].CurrentIndex = 0

            node_tmpl_keys = list(NODE_GRADE_TEMPLATES.keys())
            for n_lbl in node_tmpl_keys:
                itm["CmbNodeTemplate"].AddItem(n_lbl)
            if DEFAULT_NODE_TEMPLATE_LABEL in node_tmpl_keys:
                itm["CmbNodeTemplate"].CurrentIndex = node_tmpl_keys.index(DEFAULT_NODE_TEMPLATE_LABEL)

            for cam in CAMERA_INPUT_PROFILES.keys():
                itm["CmbCamera"].AddItem(cam)

            for name in MASTER_TEMPLATES.keys():
                itm["CmbTemplate"].AddItem(name)

            itm["CmbCopyLutMode"].AddItem("Full Precision (Sliders + Residual LUT)")
            itm["CmbCopyLutMode"].AddItem("Closest Built-in CutFlow LUT Match")

            for _, label in HSL_CHANNELS:
                itm["CmbHslChannel"].AddItem(label)

            itm["CmbSyncScope"].AddItem("All Photos / Clips")
            itm["CmbSyncScope"].AddItem("Same Camera Metadata")
            itm["CmbSyncScope"].AddItem("Flagged Clips Only")
        finally:
            self._updating_ui = False

        self._sync_apply_master_button_caption()
        self._reload_lut_categories_combo()
        self._refresh_saved_presets_combo()

    def _sync_apply_master_button_caption(self):
        info = resolve_node_template_info(self.itm["CmbNodeTemplate"].CurrentText)
        n = info["num_nodes"]
        suffix = "PowerGrade + CST" if n >= 20 else f"{n}-Node Template + CST"
        self.itm["BtnApplyMaster"].Text = f"Apply {suffix}"

    def _reload_lut_categories_combo(self, keep_category=None):
        self._updating_ui = True
        sel_idx = 0
        try:
            self.itm["CmbLutCat"].Clear()
            self._cat_keys = self.catalog.get_category_names()
            for c_key in self._cat_keys:
                friendly = self.catalog.get_category_label(c_key)
                cnt = len(self.catalog.get_luts_in_category(c_key))
                self.itm["CmbLutCat"].AddItem(f"{friendly} ({cnt})")
            if keep_category and keep_category in self._cat_keys:
                sel_idx = self._cat_keys.index(keep_category)
            if self._cat_keys:
                self.itm["CmbLutCat"].CurrentIndex = sel_idx
        finally:
            self._updating_ui = False

        if self._cat_keys:
            self._populate_lut_items_for_category(self._cat_keys[sel_idx])

    def _selected_lut_category_key(self):
        if not self._cat_keys:
            return ""
        idx = max(0, min(len(self._cat_keys) - 1, int(self.itm["CmbLutCat"].CurrentIndex)))
        return self._cat_keys[idx]

    def _selected_hsl_channel_key(self):
        idx = max(0, min(len(HSL_CHANNELS) - 1, int(self.itm["CmbHslChannel"].CurrentIndex)))
        return HSL_CHANNELS[idx][0]

    def _populate_lut_items_for_category(self, category):
        self._updating_ui = True
        try:
            self.itm["CmbLutItem"].Clear()
            self._current_cat_luts = list(self.catalog.get_luts_in_category(category))
            for entry in self._current_cat_luts:
                self.itm["CmbLutItem"].AddItem(entry["cutflow_name"])
        finally:
            self._updating_ui = False

    def _refresh_saved_presets_combo(self):
        self.itm["CmbSavedPresets"].Clear()
        names = []
        if os.path.isdir(PRESETS_DIR):
            names = [os.path.splitext(f)[0] for f in sorted(os.listdir(PRESETS_DIR)) if f.lower().endswith(".json")]
        if names:
            for n in names:
                self.itm["CmbSavedPresets"].AddItem(n)
            self.itm["CmbSavedPresets"].Enabled = True
            self.itm["BtnLoadPreset"].Enabled = True
            self.itm["BtnDeletePreset"].Enabled = True
        else:
            self.itm["CmbSavedPresets"].AddItem("(No saved presets)")
            self.itm["CmbSavedPresets"].Enabled = False
            self.itm["BtnLoadPreset"].Enabled = False
            self.itm["BtnDeletePreset"].Enabled = False

    # --------------------------------------------------------------------------
    # Live Target Context & Header Badges (Plan B)
    # --------------------------------------------------------------------------
    @staticmethod
    def _truncate_text(text, limit=28):
        s = str(text or "")
        return s if len(s) <= limit else (s[: limit - 2] + "..")

    def _update_header_badges(self, ctx):
        ncount = int(ctx.get("node_count", 0))
        expected = int(ctx.get("expected_node_count", 12))

        if ncount >= expected and expected > 0:
            self.itm["BadgeNodes"].Text = f"{expected} Nodes Ready"
            self.itm["BadgeNodes"].StyleSheet = PILL_STYLES["READY"]
        else:
            self.itm["BadgeNodes"].Text = f"{ncount}/{expected} Nodes"
            self.itm["BadgeNodes"].StyleSheet = PILL_STYLES["WARN"]

        if ctx.get("clip") is not None:
            if ctx.get("is_photo_album"):
                prefix = "Photo Album"
            elif ctx.get("is_photo_clip"):
                prefix = "Photo"
            else:
                prefix = "Timeline"
            short_name = self._truncate_text(ctx["clip_name"], 22)
            self.itm["LblActiveTarget"].Text = f"{prefix}: {short_name}"
            self.itm["LblActiveTarget"].ToolTip = f"Active {prefix}: {ctx['clip_name']}"
        elif ctx.get("existing_album_names"):
            alb = self._truncate_text(ctx["existing_album_names"][-1], 20)
            self.itm["LblActiveTarget"].Text = f"Media Pool: {alb}"
        elif ctx.get("album_photo_items") or ctx.get("folder_video_items"):
            p_cnt = len(ctx.get("album_photo_items") or [])
            v_cnt = len(ctx.get("folder_video_items") or [])
            self.itm["LblActiveTarget"].Text = f"Media Pool: {p_cnt} photos, {v_cnt} videos"
        else:
            self.itm["LblActiveTarget"].Text = "Target: Open Photo Album or Timeline"

    def _reset_before_after_ui_button(self):
        self._before_preview_active = False
        self.itm["BtnBeforeAfter"].Text = "Before/After"
        self.itm["BtnBeforeAfter"].StyleSheet = BTN_SURFACE_QSS

    def refresh_target_context(self, initial=False, silent=False):
        ctx = self.bridge.inspect_media_context()
        self._reset_before_after_ui_button()

        clip = ctx["clip"]
        if not clip:
            self._active_clip_uid = "no_clip"
            self._update_header_badges(ctx)
            if not initial and not silent:
                self.notify(
                    "WARNING",
                    "Create or open a Photo Album or Timeline in DaVinci Resolve's Media Pool, then click Refresh.",
                )
            self.run_diagnostics()
            return None

        self._active_clip_uid = ctx["clip_uid"]
        self.state = self.bridge.load_clip_state(clip)
        expected = resolve_node_template_info(self.state.get("node_template_id"))["num_nodes"]
        ctx["expected_node_count"] = expected
        self._update_header_badges(ctx)

        self.itm["BtnRestoreCopy"].Enabled = (self._active_clip_uid in self._pre_copy_backups)
        self._push_state_to_ui()
        self.run_diagnostics()

        if not initial and not silent:
            kind = "Photo Album" if ctx.get("is_photo_album") else "Clip"
            if ctx["node_count"] < expected:
                self.notify(
                    "INFO",
                    f"{kind} '{ctx['clip_name']}' detected. Click '{self.itm['BtnApplyMaster'].Text}' to build nodes.",
                )
            else:
                self.notify("SUCCESS", f"{kind} '{ctx['clip_name']}' ready ({expected} labeled nodes + CST active).")
        return clip

    def _ensure_active_clip_before_edit(self, auto_init_12nodes=False):
        ctx = self.bridge.inspect_media_context()
        auto_on = bool(self.itm["ChkAutoSync"].Checked)

        clip = ctx["clip"]
        if not clip:
            self._update_header_badges(ctx)
            self.notify(
                "ERROR",
                "No active Photo Album or Timeline found. Create/open one in Resolve's Media Pool first.",
            )
            return None, None, None

        if auto_on and ctx["clip_uid"] != self._active_clip_uid and self._active_clip_uid != "no_clip":
            self._active_clip_uid = ctx["clip_uid"]
            self.state = self.bridge.load_clip_state(clip)
            self._reset_before_after_ui_button()
            self.itm["BtnRestoreCopy"].Enabled = (self._active_clip_uid in self._pre_copy_backups)
        else:
            self._active_clip_uid = ctx["clip_uid"]

        if self._before_preview_active:
            self._reset_before_after_ui_button()
            self.bridge.set_before_after_bypass(clip, self.state, bypass_grade=False)

        if auto_init_12nodes:
            expected = resolve_node_template_info(self.itm["CmbNodeTemplate"].CurrentText)["num_nodes"]
            is_proxy = bool(getattr(clip, "is_photo_album_proxy", False))
            if is_proxy:
                ready = bool(self.state.get("cst_ofx_ready"))
                ncount = int(self.state.get("applied_node_count", 0)) if ready else 0
            else:
                graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
                ncount = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0

            if ncount < expected:
                ok_m, _, _ = self.bridge.apply_or_initialize_12node_master(
                    self.itm["CmbTemplate"].CurrentText,
                    self.itm["CmbCamera"].CurrentText,
                    self.state,
                    node_template_label=self.itm["CmbNodeTemplate"].CurrentText,
                    apply_template_fx_defaults=False,
                )
                if ok_m:
                    ctx = self.bridge.inspect_media_context()

        self._update_header_badges(ctx)
        return ctx["project"], ctx["active_container"], clip

    def _update_active_lut_banner(self):
        lut_val = self.state.get("lut_rel_path", "")
        if not lut_val:
            self.itm["LblActiveLut"].Text = "Active LUT: (None)"
            return
        matched = self.catalog.find_by_resolve_lut_value(lut_val)
        if matched:
            self.itm["LblActiveLut"].Text = f"Active LUT: {self._truncate_text(matched['cutflow_name'], 28)}"
            if matched["category"] in self._cat_keys:
                cat_i = self._cat_keys.index(matched["category"])
                if self.itm["CmbLutCat"].CurrentIndex != cat_i:
                    self.itm["CmbLutCat"].CurrentIndex = cat_i
                    self._populate_lut_items_for_category(matched["category"])
                names = [e["cutflow_name"] for e in self._current_cat_luts]
                if matched["cutflow_name"] in names:
                    self.itm["CmbLutItem"].CurrentIndex = names.index(matched["cutflow_name"])
        else:
            stem = os.path.splitext(os.path.basename(lut_val))[0]
            self.itm["LblActiveLut"].Text = f"Active LUT: {self._truncate_text(stem, 28)}"

    def _push_state_to_ui(self):
        self._updating_ui = True
        try:
            itm = self.itm
            s = self.state

            node_lbl = resolve_node_template_label(s.get("node_template_id"))
            node_keys = list(NODE_GRADE_TEMPLATES.keys())
            if node_lbl in node_keys:
                itm["CmbNodeTemplate"].CurrentIndex = node_keys.index(node_lbl)
            self._sync_apply_master_button_caption()

            cam_lbl = resolve_camera_label(s.get("camera_profile"))
            cam_keys = list(CAMERA_INPUT_PROFILES.keys())
            if cam_lbl in cam_keys:
                itm["CmbCamera"].CurrentIndex = cam_keys.index(cam_lbl)

            tmpl_lbl = resolve_template_label(s.get("template_id"))
            tmpl_keys = list(MASTER_TEMPLATES.keys())
            if tmpl_lbl in tmpl_keys:
                itm["CmbTemplate"].CurrentIndex = tmpl_keys.index(tmpl_lbl)

            ui_map = [
                ("temp", "SldTemp", "EdtTemp"),
                ("tint", "SldTint", "EdtTint"),
                ("exposure", "SldExp", "EdtExp"),
                ("offset", "SldOff", "EdtOff"),
                ("contrast", "SldCon", "EdtCon"),
                ("saturation", "SldSat", "EdtSat"),
                ("highlights", "SldHi", "EdtHi"),
                ("shadows", "SldSh", "EdtSh"),
                ("whites", "SldWh", "EdtWh"),
                ("blacks", "SldBl", "EdtBl"),
                ("vibrance", "SldVib", "EdtVib"),
                ("skin_prot", "SldSkinProt", "EdtSkinProt"),
            ]
            for key, sld_id, edt_id in ui_map:
                spec = PARAM_SPECS[key]
                val = float(s.get(key, spec["default"]))
                itm[sld_id].Value = int(round(val / spec["step"]))
                itm[edt_id].Text = spec["fmt"].format(val)

            self._push_current_hsl_channel_to_ui()

            itm["ChkNR"].Checked = bool(s.get("nr_on", False))
            itm["ChkHalation"].Checked = bool(s.get("halation_on", False))
            itm["ChkGlow"].Checked = bool(s.get("glow_on", False))
            itm["ChkVignette"].Checked = bool(s.get("vignette_on", False))
            itm["ChkBlur"].Checked = bool(s.get("blur_on", False))
            itm["ChkHSL"].Checked = bool(s.get("hsl_on", True))
            itm["ChkTone"].Checked = bool(s.get("tone_on", True))
            itm["ChkLutOn"].Checked = bool(s.get("lut_on", True))

            itm["ChkLockWB"].Checked = bool(s.get("lock_wb", False))
            itm["ChkLockExp"].Checked = bool(s.get("lock_exp", False))
            itm["ChkLockCon"].Checked = bool(s.get("lock_con", False))
            itm["ChkLockSat"].Checked = bool(s.get("lock_sat", False))
            itm["ChkLockHSL"].Checked = bool(s.get("lock_hsl", False))
            itm["ChkLockTone"].Checked = bool(s.get("lock_tone", False))
            itm["ChkLockLut"].Checked = bool(s.get("lock_lut", False))

            self._update_active_lut_banner()
        finally:
            self._updating_ui = False

    def _push_current_hsl_channel_to_ui(self):
        ch_key = self._selected_hsl_channel_key()
        hsl_dict = self.state.get("hsl") or make_default_hsl_dict()
        ch_data = hsl_dict.get(ch_key) or {"h": 0.0, "s": 0.0, "l": 0.0}
        for sub_k, param_k, sld_id, edt_id in (
            ("h", "hsl_hue", "SldHslH", "EdtHslH"),
            ("s", "hsl_sat", "SldHslS", "EdtHslS"),
            ("l", "hsl_lum", "SldHslL", "EdtHslL"),
        ):
            spec = PARAM_SPECS[param_k]
            v = float(ch_data.get(sub_k, 0.0))
            self.itm[sld_id].Value = int(round(v / spec["step"]))
            self.itm[edt_id].Text = spec["fmt"].format(v)

    # --------------------------------------------------------------------------
    # Live Parameter Application Dispatcher
    # --------------------------------------------------------------------------
    def _apply_param_to_resolve(self, key, new_val):
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return

        if key in ("hsl_hue", "hsl_sat", "hsl_lum"):
            if self.state.get("lock_hsl"):
                self.notify("WARNING", "HSL node is locked. Uncheck Lock to edit HSL channels.")
                self._push_state_to_ui()
                return
            ch_key = self._selected_hsl_channel_key()
            if "hsl" not in self.state or not isinstance(self.state["hsl"], dict):
                self.state["hsl"] = make_default_hsl_dict()
            sub = {"hsl_hue": "h", "hsl_sat": "s", "hsl_lum": "l"}[key]
            self.state["hsl"].setdefault(ch_key, {"h": 0.0, "s": 0.0, "l": 0.0})[sub] = new_val
            self._push_state_to_ui()
            self.bridge.apply_node09_hsl(clip, self.state, project=project)
            self.bridge.save_clip_state(clip, self.state)
            return

        self.state[key] = new_val
        self._push_state_to_ui()

        if key in ("temp", "tint"):
            if self.state.get("lock_wb"):
                self.notify("WARNING", "WHITE BALANCE node is locked. Uncheck WB first.")
                return
            self.bridge.apply_node03_wb(clip, self.state)
        elif key in ("exposure", "offset"):
            if self.state.get("lock_exp"):
                self.notify("WARNING", "EXPOSURE node is locked. Uncheck Exp first.")
                return
            self.bridge.apply_node04_exposure(clip, self.state)
        elif key in ("contrast", "pivot"):
            if self.state.get("lock_con"):
                self.notify("WARNING", "CONTRAST node is locked. Uncheck Con first.")
                return
            self.bridge.apply_node05_contrast(clip, self.state)
        elif key == "saturation":
            if self.state.get("lock_sat"):
                self.notify("WARNING", "SATURATION node is locked. Uncheck Sat first.")
                return
            self.bridge.apply_node06_saturation(clip, self.state)
        elif key == "skin_prot":
            if not self.state.get("lock_hsl"):
                self.bridge.apply_node09_hsl(clip, self.state, project=project)
        elif key in ("highlights", "shadows", "whites", "blacks", "vibrance"):
            if self.state.get("lock_tone"):
                self.notify("WARNING", "SHADOW / TONE node is locked. Uncheck Lock first.")
                return
            self.bridge.apply_node10_tone_live_cdl(clip, self.state)

        self.bridge.save_clip_state(clip, self.state)

    def _on_param_slider(self, key, sld_id, edt_id):
        if self._updating_ui:
            return
        spec = PARAM_SPECS[key]
        val = max(spec["min"], min(spec["max"], self.itm[sld_id].Value * spec["step"]))
        self._updating_ui = True
        try:
            self.itm[edt_id].Text = spec["fmt"].format(val)
        finally:
            self._updating_ui = False
        self._apply_param_to_resolve(key, val)

    def _on_param_manual_edit(self, key, sld_id, edt_id):
        if self._updating_ui:
            return
        spec = PARAM_SPECS[key]
        raw = self.itm[edt_id].Text.strip().replace(",", ".")
        try:
            parsed = float(raw)
        except ValueError:
            self.notify("ERROR", f"'{raw}' is not a valid number ({spec['min']} to {spec['max']}).")
            self._push_state_to_ui()
            return

        val = max(spec["min"], min(spec["max"], parsed))
        self._apply_param_to_resolve(key, val)
        self.notify("INFO", f"Parameter set to {spec['fmt'].format(val)}.")

    def _on_param_reset(self, key, sld_id, edt_id):
        spec = PARAM_SPECS[key]
        self._apply_param_to_resolve(key, spec["default"])
        self.notify("INFO", f"Parameter reset to {spec['fmt'].format(spec['default'])}.")

    # --------------------------------------------------------------------------
    # Action Event Handlers
    # --------------------------------------------------------------------------
    def on_toggle_before_after(self, ev):
        _, _, clip = self.bridge.get_project_timeline_clip()
        if not clip:
            self.notify("WARNING", "Open a Photo Album or Timeline clip first to compare Before / After.")
            return
        self._before_preview_active = not self._before_preview_active
        ok = self.bridge.set_before_after_bypass(clip, self.state, bypass_grade=self._before_preview_active)
        if not ok:
            self._reset_before_after_ui_button()
            self.notify("WARNING", "Apply a Node Template first before toggling Before / After.")
            return
        if self._before_preview_active:
            self.itm["BtnBeforeAfter"].Text = "BEFORE (Base)"
            self.itm["BtnBeforeAfter"].StyleSheet = BTN_ACTIVE_TOGGLE_QSS
            self.notify("INFO", "BEFORE: Showing camera-normalized image (CST IN & CST OUT active). Click again for After.")
        else:
            self._reset_before_after_ui_button()
            self.notify("SUCCESS", "AFTER: Full CutFlow grade restored.")

    def on_toggle_60fps(self, ev):
        _, container, clip = self.bridge.get_project_timeline_clip()
        if not container:
            self.notify("ERROR", "No active Photo Album or Timeline detected.")
            return
        self._perf_60fps_active = not self._perf_60fps_active
        enable_fx = not self._perf_60fps_active
        n = self.bridge.set_global_performance_mode(
            container, enable_fx, active_clip=clip, active_state=self.state
        )
        if self._perf_60fps_active:
            self.itm["BtnToggle60fps"].Text = "60fps: ON"
            self.itm["BtnToggle60fps"].StyleSheet = BTN_ACTIVE_TOGGLE_QSS
            self.notify("INFO", f"60fps Performance Mode ON: Heavy FX nodes bypassed across {n} item(s).")
        else:
            self.itm["BtnToggle60fps"].Text = "60fps: OFF"
            self.itm["BtnToggle60fps"].StyleSheet = BTN_SURFACE_QSS
            self.notify("SUCCESS", f"Heavy FX nodes restored across {n} item(s).")

    def on_node_template_changed(self, ev=None):
        if self._updating_ui:
            return
        self._sync_apply_master_button_caption()
        info = resolve_node_template_info(self.itm["CmbNodeTemplate"].CurrentText)
        self.state["node_template_id"] = info["id"]
        self.notify("INFO", f"Selected '{self.itm['CmbNodeTemplate'].CurrentText}'. Click '{self.itm['BtnApplyMaster'].Text}' to apply.")

    def on_camera_or_template_changed(self, ev=None):
        """Live CST update when switching Camera or Output profile on an already-initialized clip."""
        if self._updating_ui:
            return
        _, _, clip = self.bridge.get_project_timeline_clip()
        if not clip:
            return
        is_proxy = bool(getattr(clip, "is_photo_album_proxy", False))
        if is_proxy:
            ready = bool(self.state.get("cst_ofx_ready"))
        else:
            graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
            ncount = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0
            ready = ncount >= 8 and bool(self.state.get("cst_ofx_ready"))

        if ready:
            _, level, msg = self.bridge.apply_or_initialize_12node_master(
                self.itm["CmbTemplate"].CurrentText,
                self.itm["CmbCamera"].CurrentText,
                self.state,
                node_template_label=self.itm["CmbNodeTemplate"].CurrentText,
                apply_template_fx_defaults=True,
            )
            self._push_state_to_ui()
            self.run_diagnostics()
            self.notify(level, msg)

    def on_apply_master(self, ev):
        _, level, msg = self.bridge.apply_or_initialize_12node_master(
            self.itm["CmbTemplate"].CurrentText,
            self.itm["CmbCamera"].CurrentText,
            self.state,
            node_template_label=self.itm["CmbNodeTemplate"].CurrentText,
            apply_template_fx_defaults=True,
        )
        self.refresh_target_context(initial=False, silent=True)
        self.notify(level, msg)

    def on_bake_tone_node10(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return
        if self.state.get("lock_tone"):
            self.notify("WARNING", "SHADOW / TONE node is locked.")
            return
        ok = self.bridge.bake_and_apply_node10_precision_lut(clip, self.state, project=project)
        self.bridge.save_clip_state(clip, self.state)
        self.notify(
            "SUCCESS" if ok else "ERROR",
            "Smooth 4-Zone separation curve applied to SHADOW / TONE node." if ok else "Failed to bake 4-Zone tone curve.",
        )

    def on_reset_tone(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return
        if self.state.get("lock_tone"):
            self.notify("WARNING", "SHADOW / TONE node is locked.")
            return
        for k in ("highlights", "shadows", "whites", "blacks", "vibrance"):
            self.state[k] = 0.0
        self._push_state_to_ui()
        self.bridge.bake_and_apply_node10_precision_lut(clip, self.state, project=project)
        self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "Shadow & Tone sliders reset to 0.")

    def on_reset_all_hsl(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return
        if self.state.get("lock_hsl"):
            self.notify("WARNING", "HSL node is locked.")
            return
        self.state["hsl"] = make_default_hsl_dict()
        self.state["skin_prot"] = 50.0
        self._push_state_to_ui()
        self.bridge.apply_node09_hsl(clip, self.state, project=project)
        self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "All 8 HSL color channels reset to neutral.")

    def on_reset_primary(self, ev):
        _, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        defaults = make_default_clip_state()
        if not self.state.get("lock_wb"):
            self.state["temp"] = defaults["temp"]
            self.state["tint"] = defaults["tint"]
        if not self.state.get("lock_exp"):
            self.state["exposure"] = defaults["exposure"]
            self.state["offset"] = defaults["offset"]
        if not self.state.get("lock_con"):
            self.state["contrast"] = defaults["contrast"]
            self.state["pivot"] = defaults["pivot"]
        if not self.state.get("lock_sat"):
            self.state["saturation"] = defaults["saturation"]
        self._push_state_to_ui()
        if clip:
            if getattr(clip, "is_photo_album_proxy", False):
                self.bridge.apply_all_unlocked_nodes(clip, self.state)
            else:
                self.bridge.apply_node03_wb(clip, self.state)
                self.bridge.apply_node04_exposure(clip, self.state)
                self.bridge.apply_node05_contrast(clip, self.state)
                self.bridge.apply_node06_saturation(clip, self.state)
            self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "Primary controls (WB, Exposure, Contrast, Saturation) reset to neutral.")

    def on_pick_reference(self, ev):
        path = self.fusion.RequestFile(
            "",
            "",
            {"FReqB_Saving": False, "FReqS_Title": "Select Reference Image for Color Match (JPG / JPEG / PNG)"},
        )
        if path and os.path.exists(str(path)):
            self.selected_ref_path = str(path)
            base = os.path.basename(self.selected_ref_path)
            self.itm["LblRefName"].StyleSheet = f"color: {TEAL_ACCENT_HEX}; font-size: 11px; font-weight: bold;"
            self.itm["LblRefName"].Text = self._truncate_text(base, 26)
            self.itm["LblRefName"].ToolTip = self.selected_ref_path
            self.notify("INFO", f"Reference '{base}' loaded. Click 'Match Reference Color'.")

    def _update_top_match_buttons(self, matches):
        self._top_lut_matches = list(matches or [])
        btn_ids = ("BtnMatch1", "BtnMatch2", "BtnMatch3")
        for idx, bid in enumerate(btn_ids):
            if idx < len(self._top_lut_matches):
                m = self._top_lut_matches[idx]
                short = self._truncate_text(m["short_name"], 11)
                self.itm[bid].Text = f"#{idx + 1} {short}"
                self.itm[bid].ToolTip = f"Apply {m['cutflow_name']} ({m['category_label']}) to LUT node"
                self.itm[bid].Enabled = True
            else:
                self.itm[bid].Text = f"#{idx + 1} -"
                self.itm[bid].Enabled = False

    def on_apply_top_match(self, match_idx):
        if match_idx >= len(self._top_lut_matches):
            return
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return
        if self.state.get("lock_lut"):
            self.notify("WARNING", "Creative LUT node is locked.")
            return
        target = self._top_lut_matches[match_idx]
        self.state["lut_category"] = target["category"]
        self.state["lut_on"] = True
        self._updating_ui = True
        self.itm["ChkLutOn"].Checked = True
        self._updating_ui = False
        if not getattr(clip, "is_photo_album_proxy", False):
            self.bridge.apply_node_toggles(clip, self.state)
        if self.bridge.apply_node12_lut(clip, target["abs_path"], self.state, project=project):
            self.bridge.save_clip_state(clip, self.state)
            self._push_state_to_ui()
            self.notify("SUCCESS", f"Match #{match_idx + 1} '{target['cutflow_name']}' applied to LUT node.")
        else:
            self.notify("ERROR", "Failed to apply LUT to node.")

    def on_run_copy_preset(self, ev):
        if not HAS_IMAGE_DEPS:
            self.notify("ERROR", f"Packages numpy & pillow are missing in {sys.executable}.")
            return
        if not self.selected_ref_path or not os.path.exists(self.selected_ref_path):
            self.notify("ERROR", "Click 'Select Image...' and pick a reference JPG/PNG first.")
            return

        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not project or not clip:
            return

        clip_uid = self.bridge.get_clip_uid(clip)
        if clip_uid not in self._pre_copy_backups:
            self._pre_copy_backups[clip_uid] = copy.deepcopy(self.state)

        self.notify("INFO", "Analyzing reference image & decomposing look across CutFlow nodes...")
        uid_slug = sanitize_filename(clip_uid, 18)
        src_still = os.path.join(TEMP_DIR, f"src_base_{uid_slug}.png")
        if not self.bridge.export_clean_source_still(project, clip, src_still):
            self.notify("ERROR", "Could not capture source frame. Open the photo/clip on the Color Page and retry.")
            return

        strength = max(0.10, min(1.00, self.itm["SldCopyStr"].Value / 100.0))
        protect_skin = bool(self.itm["ChkCopySkin"].Checked)
        lut_mode_idx = int(self.itm["CmbCopyLutMode"].CurrentIndex)
        tmpl_info = resolve_template_info(self.itm["CmbTemplate"].CurrentText)
        is_srgb_out = tmpl_info["id"] == "photo_album_srgb"

        ref_stem = os.path.splitext(os.path.basename(self.selected_ref_path))[0]
        residual_fname = format_cutflow_lut_filename(f"Copy_{ref_stem}_{uid_slug}")
        residual_cube = os.path.join(self._writable_copy_lut_dir(), residual_fname) if lut_mode_idx == 0 else None

        try:
            res = decompose_reference_to_12nodes(
                src_still,
                self.selected_ref_path,
                out_residual_cube_path=residual_cube,
                lut_catalog=self.catalog,
                strength=strength,
                protect_skin=protect_skin,
                lut_mode_idx=lut_mode_idx,
                out_srgb=is_srgb_out,
            )
        except Exception as exc:
            self.notify("ERROR", f"Reference Color Match failed: {exc}")
            return

        params = res["params"]
        if not self.state.get("lock_wb"):
            self.state["temp"] = params["temp"]
            self.state["tint"] = params["tint"]
        if not self.state.get("lock_exp"):
            self.state["exposure"] = params["exposure"]
            self.state["offset"] = params["offset"]
        if not self.state.get("lock_con"):
            self.state["contrast"] = params["contrast"]
        if not self.state.get("lock_sat"):
            self.state["saturation"] = params["saturation"]
        if not self.state.get("lock_hsl") and isinstance(params.get("hsl"), dict):
            self.state["hsl"] = params["hsl"]
            self.state["skin_prot"] = params.get("skin_prot", 65.0 if protect_skin else 35.0)
            self.state["hsl_on"] = True
        if not self.state.get("lock_tone"):
            for k in ("highlights", "shadows", "whites", "blacks", "vibrance"):
                if k in params:
                    self.state[k] = params[k]
            self.state["tone_on"] = True

        for k in ("nr_on", "halation_on", "glow_on"):
            self.state[k] = params[k]

        top_matches = res["top_lut_matches"]
        self._update_top_match_buttons(top_matches)

        if not self.state.get("lock_lut"):
            if lut_mode_idx == 0 and res["residual_cube_path"]:
                self.last_residual_lut = res["residual_cube_path"]
                self.state["lut_on"] = True
                if getattr(clip, "is_photo_album_proxy", False):
                    self.bridge._record_lut_rel_path_in_state(self.state, self.last_residual_lut)
                else:
                    self.bridge.apply_node12_lut(clip, self.last_residual_lut, self.state, project=project)
            elif lut_mode_idx == 1 and top_matches:
                best = top_matches[0]
                self.state["lut_category"] = best["category"]
                self.state["lut_on"] = True
                if getattr(clip, "is_photo_album_proxy", False):
                    self.bridge._record_lut_rel_path_in_state(self.state, best["abs_path"])
                else:
                    self.bridge.apply_node12_lut(clip, best["abs_path"], self.state, project=project)

        self.bridge.apply_all_unlocked_nodes(
            clip,
            self.state,
            template_label=self.itm["CmbTemplate"].CurrentText,
            camera_label=self.itm["CmbCamera"].CurrentText,
            project=project,
        )
        self.bridge.save_clip_state(clip, self.state)
        self.itm["BtnRestoreCopy"].Enabled = True
        self.itm["LblCopyRecipe"].Text = f"Recipe: {res.get('recipe_summary', '')}"
        self._push_state_to_ui()
        self.run_diagnostics()
        self.notify("SUCCESS", "Reference color matched! Toggle Before/After above or fine-tune sliders in Primary & Color.")

    def on_restore_pre_copy(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=False)
        if not clip:
            return
        clip_uid = self.bridge.get_clip_uid(clip)
        backup = self._pre_copy_backups.pop(clip_uid, None)
        if not backup:
            self.notify("INFO", "No pre-match state history found for this item.")
            self.itm["BtnRestoreCopy"].Enabled = False
            return

        self.state = copy.deepcopy(backup)
        if not self.state.get("lut_rel_path") and not getattr(clip, "is_photo_album_proxy", False):
            self.bridge.apply_node12_lut(clip, "", self.state, project=project)
        self.bridge.apply_all_unlocked_nodes(
            clip,
            self.state,
            template_label=resolve_template_label(self.state.get("template_id")),
            camera_label=resolve_camera_label(self.state.get("camera_profile")),
            project=project,
        )
        self.bridge.save_clip_state(clip, self.state)
        self.itm["BtnRestoreCopy"].Enabled = False
        self.itm["LblCopyRecipe"].Text = "Restored original look prior to Match Reference Color."
        self._push_state_to_ui()
        self.notify("INFO", "Restore complete: reverted to state prior to Match Reference Color.")

    def _writable_copy_lut_dir(self):
        try:
            os.makedirs(INSTALLED_CUTFLOW_COPY_DIR, exist_ok=True)
            probe = os.path.join(INSTALLED_CUTFLOW_COPY_DIR, ".write_test")
            with open(probe, "w", encoding="utf-8") as f:
                f.write("ok")
            os.remove(probe)
            return INSTALLED_CUTFLOW_COPY_DIR
        except Exception:
            return TEMP_DIR

    def _resolve_active_node12_abs_cube(self):
        lut_val = self.state.get("lut_rel_path", "")
        if not lut_val:
            return ""
        if os.path.isabs(lut_val) and os.path.isfile(lut_val):
            return lut_val
        matched = self.catalog.find_by_resolve_lut_value(lut_val)
        if matched and os.path.isfile(matched["abs_path"]):
            return matched["abs_path"]
        return ""

    def on_save_perm_lut(self, ev):
        project, _, _ = self.bridge.get_project_timeline_clip()
        raw_name = self.itm["EdtPermLutName"].Text.strip()
        if not raw_name:
            self.notify("WARNING", "Enter a custom LUT name first (saved automatically as CutFlow_YourName.cube).")
            return

        src_cube_to_save = ""
        if HAS_IMAGE_DEPS:
            tmpl_info = resolve_template_info(self.itm["CmbTemplate"].CurrentText)
            active_n12_abs = self._resolve_active_node12_abs_cube() or (
                self.last_residual_lut if os.path.isfile(self.last_residual_lut) else ""
            )
            tmp_baked = os.path.join(TEMP_DIR, format_cutflow_lut_filename(raw_name))
            baked = bake_full_grade_to_cutflow_cube(
                tmp_baked,
                self.state,
                node12_cube_path=active_n12_abs,
                lut_size=33,
                out_srgb=(tmpl_info["id"] == "photo_album_srgb"),
            )
            if baked and os.path.isfile(baked):
                src_cube_to_save = baked

        if not src_cube_to_save:
            src_cube_to_save = self.last_residual_lut or self._resolve_active_node12_abs_cube()

        ok, msg = self.bridge.save_permanent_lut(project, src_cube_to_save, raw_name)
        if ok:
            self.itm["EdtPermLutName"].Text = ""
            self._reload_lut_categories_combo(keep_category=LutCatalog.CUSTOM_CATEGORY_KEY)
        self.notify("SUCCESS" if ok else "ERROR", msg)

    def on_apply_selected_lut(self, ev=None):
        if self._updating_ui:
            return
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return
        if self.state.get("lock_lut"):
            self.notify("WARNING", "Creative LUT node is locked.")
            return

        cat = self._selected_lut_category_key()
        sel_name = self.itm["CmbLutItem"].CurrentText
        entries = self.catalog.get_luts_in_category(cat)
        target = next((e for e in entries if e["cutflow_name"] == sel_name or e["filename"] == sel_name), None)
        if not target:
            self.notify("ERROR", "Select a LUT from the dropdown first.")
            return

        self.state["lut_category"] = cat
        self.state["lut_on"] = True
        self._updating_ui = True
        self.itm["ChkLutOn"].Checked = True
        self._updating_ui = False
        if not getattr(clip, "is_photo_album_proxy", False):
            self.bridge.apply_node_toggles(clip, self.state)

        if self.bridge.apply_node12_lut(clip, target["abs_path"], self.state, project=project):
            self.bridge.save_clip_state(clip, self.state)
            self._updating_ui = True
            self.itm["LblActiveLut"].Text = f"Active LUT: {self._truncate_text(target['cutflow_name'], 28)}"
            self._updating_ui = False
            self.notify("SUCCESS", f"Applied '{target['cutflow_name']}' to Creative LUT node.")
        else:
            self.notify("ERROR", "Failed to apply LUT. Open Project Settings -> Color Management -> Update Lists.")

    def _step_lut(self, delta):
        count = len(self._current_cat_luts)
        if count <= 0:
            return
        self._updating_ui = True
        try:
            idx = (self.itm["CmbLutItem"].CurrentIndex + delta) % count
            self.itm["CmbLutItem"].CurrentIndex = idx
        finally:
            self._updating_ui = False
        self.on_apply_selected_lut()

    def on_clear_node12(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=False)
        if not clip:
            return
        if self.state.get("lock_lut"):
            self.notify("WARNING", "Creative LUT node is locked.")
            return
        self.bridge.apply_node12_lut(clip, "", self.state, project=project)
        self.state["lut_rel_path"] = ""
        self.bridge.save_clip_state(clip, self.state)
        self._update_active_lut_banner()
        self.notify("INFO", "Cleared Creative LUT node.")

    def on_toggle_checks(self, ev):
        if self._updating_ui:
            return
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return
        self.state["nr_on"] = bool(self.itm["ChkNR"].Checked)
        self.state["halation_on"] = bool(self.itm["ChkHalation"].Checked)
        self.state["glow_on"] = bool(self.itm["ChkGlow"].Checked)
        self.state["vignette_on"] = bool(self.itm["ChkVignette"].Checked)
        self.state["blur_on"] = bool(self.itm["ChkBlur"].Checked)
        self.state["hsl_on"] = bool(self.itm["ChkHSL"].Checked)
        self.state["tone_on"] = bool(self.itm["ChkTone"].Checked)
        self.state["lut_on"] = bool(self.itm["ChkLutOn"].Checked)

        if not getattr(clip, "is_photo_album_proxy", False):
            self.bridge.apply_node07_08_postfx_fallbacks(clip, state=self.state, project=project)
        self.bridge.apply_node_toggles(clip, self.state)
        self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "Node enable/bypass states updated.")

    def on_lock_checks(self, ev):
        if self._updating_ui:
            return
        _, _, clip = self.bridge.get_project_timeline_clip()
        self.state["lock_wb"] = bool(self.itm["ChkLockWB"].Checked)
        self.state["lock_exp"] = bool(self.itm["ChkLockExp"].Checked)
        self.state["lock_con"] = bool(self.itm["ChkLockCon"].Checked)
        self.state["lock_sat"] = bool(self.itm["ChkLockSat"].Checked)
        self.state["lock_hsl"] = bool(self.itm["ChkLockHSL"].Checked)
        self.state["lock_tone"] = bool(self.itm["ChkLockTone"].Checked)
        self.state["lock_lut"] = bool(self.itm["ChkLockLut"].Checked)
        if clip:
            self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "Node protection locks updated.")

    def on_run_selective_sync(self, ev):
        project, container, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=False)
        if not container or not clip:
            return
        scope_map = {
            0: "All",
            1: "Same Camera Metadata",
            2: "Flagged Clips Only",
        }
        scope = scope_map.get(self.itm["CmbSyncScope"].CurrentIndex, "All")
        sync_light = bool(self.itm["ChkSyncLight"].Checked)
        sync_style = bool(self.itm["ChkSyncStyle"].Checked)

        count = self.bridge.selective_sync_clips(
            project,
            container,
            clip,
            self.state,
            template_label=self.itm["CmbTemplate"].CurrentText,
            camera_label=self.itm["CmbCamera"].CurrentText,
            node_template_label=self.itm["CmbNodeTemplate"].CurrentText,
            scope=scope,
            sync_master=bool(self.itm["ChkSyncMaster"].Checked),
            sync_wb=sync_light,
            sync_exp=sync_light,
            sync_con=sync_style,
            sync_sat=sync_style,
            sync_tone_hsl=sync_style,
            sync_fx=sync_style,
            sync_lut=sync_style,
        )
        if count == -1:
            self.notify("SUCCESS", f"Batch grade applied to all photos in Photo Album '{clip.GetName()}'.")
        elif count > 0:
            self.notify("SUCCESS", f"Batch grade synced to {count} other clip(s) in Timeline.")
        else:
            self.notify("WARNING", "No other matching photos or clips found in the active sequence.")

    def on_save_preset(self, ev):
        raw_name = self.itm["EdtPresetName"].Text.strip()
        if not raw_name:
            self.notify("WARNING", "Type a preset name first.")
            return
        safe = sanitize_filename(raw_name, 48)
        out_path = os.path.join(PRESETS_DIR, f"{safe}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)
        self._refresh_saved_presets_combo()
        self.itm["EdtPresetName"].Text = ""
        self.notify("SUCCESS", f"Preset '{safe}' saved.")

    def on_load_preset(self, ev):
        if not self.itm["BtnLoadPreset"].Enabled:
            return
        name = self.itm["CmbSavedPresets"].CurrentText
        if not name or name.startswith("("):
            return
        path = os.path.join(PRESETS_DIR, f"{name}.json")
        if not os.path.exists(path):
            self.notify("ERROR", f"Preset '{name}' not found.")
            return
        with open(path, "r", encoding="utf-8") as f:
            loaded = json.load(f)

        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not self.state.get("lock_wb"):
            self.state["temp"] = loaded.get("temp", 0.0)
            self.state["tint"] = loaded.get("tint", 0.0)
        if not self.state.get("lock_exp"):
            self.state["exposure"] = loaded.get("exposure", 0.0)
            self.state["offset"] = loaded.get("offset", 0.0)
        if not self.state.get("lock_con"):
            self.state["contrast"] = loaded.get("contrast", 1.0)
            self.state["pivot"] = loaded.get("pivot", 0.336)
        if not self.state.get("lock_sat"):
            self.state["saturation"] = loaded.get("saturation", 50.0)
        if not self.state.get("lock_tone"):
            for k in ("highlights", "shadows", "whites", "blacks", "vibrance"):
                if k in loaded:
                    self.state[k] = loaded[k]
        if not self.state.get("lock_hsl") and isinstance(loaded.get("hsl"), dict):
            self.state["hsl"] = loaded["hsl"]
            self.state["skin_prot"] = loaded.get("skin_prot", 50.0)
        for k in ("nr_on", "halation_on", "glow_on", "vignette_on", "blur_on", "hsl_on", "tone_on", "lut_on"):
            if k in loaded:
                self.state[k] = loaded[k]
        if not self.state.get("lock_lut") and loaded.get("lut_rel_path"):
            self.state["lut_rel_path"] = loaded["lut_rel_path"]
            self.state["lut_category"] = loaded.get("lut_category", "")

        self._push_state_to_ui()
        if clip:
            self.bridge.apply_all_unlocked_nodes(clip, self.state, project=project)
            self.bridge.save_clip_state(clip, self.state)
        self.notify("SUCCESS", f"Preset '{name}' loaded and applied.")

    def on_delete_preset(self, ev):
        if not self.itm["BtnDeletePreset"].Enabled:
            return
        name = self.itm["CmbSavedPresets"].CurrentText
        if not name or name.startswith("("):
            return
        path = os.path.join(PRESETS_DIR, f"{name}.json")
        if os.path.exists(path):
            try:
                os.remove(path)
                self._refresh_saved_presets_combo()
                self.notify("INFO", f"Preset '{name}' deleted.")
            except OSError as exc:
                self.notify("ERROR", f"Failed to delete preset: {exc}")

    def run_diagnostics(self, ev=None):
        ctx = self.bridge.inspect_media_context()
        cat_cnt = len(self.catalog.get_category_names())
        lines = [
            f"CutFlow v{PLUGIN_VERSION} | {self.catalog.total_count()} LUTs across {cat_cnt} Categories",
            f"Reference Match : {'READY (numpy + pillow)' if HAS_IMAGE_DEPS else 'MISSING -> pip install numpy pillow'}",
            f"Node Templates  : 8-Node Simple | 12-Node Standard | 14-Node Masking | 20-Node PowerGrade",
        ]
        lines.extend(self.bridge.inspect_12node_diagnostics(ctx["clip"]))
        self.itm["TxtDiag"].PlainText = "\n".join(lines)

    # --------------------------------------------------------------------------
    # Event Wiring
    # --------------------------------------------------------------------------
    def _bind_events(self):
        on = self.dlg.On
        on.CutFlowWin.Close = lambda ev: self.disp.ExitLoop()

        def on_tab_switch(ev):
            self.itm["MainStack"].CurrentIndex = ev["Index"]
            if bool(self.itm["ChkAutoSync"].Checked):
                self.refresh_target_context(initial=False, silent=True)

        on.MainTabs.CurrentChanged = on_tab_switch
        on.SubTabsToneHsl.CurrentChanged = lambda ev: setattr(self.itm["SubStackToneHsl"], "CurrentIndex", ev["Index"])

        on.BtnBeforeAfter.Clicked = self.on_toggle_before_after
        on.BtnToggle60fps.Clicked = self.on_toggle_60fps
        on.BtnRefreshTarget.Clicked = lambda ev: self.refresh_target_context(initial=False, silent=False)

        on.CmbNodeTemplate.CurrentIndexChanged = self.on_node_template_changed
        on.CmbCamera.CurrentIndexChanged = self.on_camera_or_template_changed
        on.CmbTemplate.CurrentIndexChanged = self.on_camera_or_template_changed
        on.BtnApplyMaster.Clicked = self.on_apply_master
        on.BtnPickRef.Clicked = self.on_pick_reference
        on.BtnRunCopyPreset.Clicked = self.on_run_copy_preset
        on.BtnRestoreCopy.Clicked = self.on_restore_pre_copy
        on.BtnSavePermLut.Clicked = self.on_save_perm_lut

        on.BtnMatch1.Clicked = lambda ev: self.on_apply_top_match(0)
        on.BtnMatch2.Clicked = lambda ev: self.on_apply_top_match(1)
        on.BtnMatch3.Clicked = lambda ev: self.on_apply_top_match(2)

        def on_copy_str_sld(ev):
            if not self._updating_ui:
                self._updating_ui = True
                self.itm["EdtCopyStr"].Text = f"{self.itm['SldCopyStr'].Value}%"
                self._updating_ui = False

        def on_copy_str_edt(ev):
            if not self._updating_ui:
                raw = self.itm["EdtCopyStr"].Text.replace("%", "").strip()
                try:
                    v = max(10, min(100, int(float(raw))))
                except ValueError:
                    v = 85
                self._updating_ui = True
                self.itm["SldCopyStr"].Value = v
                self.itm["EdtCopyStr"].Text = f"{v}%"
                self._updating_ui = False

        on.SldCopyStr.ValueChanged = on_copy_str_sld
        on.EdtCopyStr.EditingFinished = on_copy_str_edt

        bindings = [
            ("temp", "SldTemp", "EdtTemp", "BtnResTemp"),
            ("tint", "SldTint", "EdtTint", "BtnResTint"),
            ("exposure", "SldExp", "EdtExp", "BtnResExp"),
            ("offset", "SldOff", "EdtOff", "BtnResOff"),
            ("contrast", "SldCon", "EdtCon", "BtnResCon"),
            ("saturation", "SldSat", "EdtSat", "BtnResSat"),
            ("highlights", "SldHi", "EdtHi", "BtnResHi"),
            ("shadows", "SldSh", "EdtSh", "BtnResSh"),
            ("whites", "SldWh", "EdtWh", "BtnResWh"),
            ("blacks", "SldBl", "EdtBl", "BtnResBl"),
            ("vibrance", "SldVib", "EdtVib", "BtnResVib"),
            ("hsl_hue", "SldHslH", "EdtHslH", "BtnResHslH"),
            ("hsl_sat", "SldHslS", "EdtHslS", "BtnResHslS"),
            ("hsl_lum", "SldHslL", "EdtHslL", "BtnResHslL"),
            ("skin_prot", "SldSkinProt", "EdtSkinProt", "BtnResSkinProt"),
        ]
        for key, sld_id, edt_id, res_id in bindings:
            getattr(on, sld_id).ValueChanged = (
                lambda k=key, s=sld_id, e=edt_id: lambda ev: self._on_param_slider(k, s, e)
            )()
            getattr(on, edt_id).EditingFinished = (
                lambda k=key, s=sld_id, e=edt_id: lambda ev: self._on_param_manual_edit(k, s, e)
            )()
            getattr(on, res_id).Clicked = (
                lambda k=key, s=sld_id, e=edt_id: lambda ev: self._on_param_reset(k, s, e)
            )()

        on.BtnResetPrimary.Clicked = self.on_reset_primary
        on.BtnBakeTone10.Clicked = self.on_bake_tone_node10
        on.BtnResetTone.Clicked = self.on_reset_tone

        def on_hsl_ch_changed(ev):
            if self._updating_ui:
                return
            self._updating_ui = True
            try:
                self._push_current_hsl_channel_to_ui()
            finally:
                self._updating_ui = False

        on.CmbHslChannel.CurrentIndexChanged = on_hsl_ch_changed
        on.BtnResetAllHSL.Clicked = self.on_reset_all_hsl

        def on_cat_changed(ev):
            if self._updating_ui:
                return
            self._populate_lut_items_for_category(self._selected_lut_category_key())

        def on_lut_item_picked(ev):
            if self._updating_ui:
                return
            _, _, active_clip = self.bridge.get_project_timeline_clip()
            if active_clip:
                self.on_apply_selected_lut()

        on.CmbLutCat.CurrentIndexChanged = on_cat_changed
        on.CmbLutItem.CurrentIndexChanged = on_lut_item_picked
        on.BtnApplyLut.Clicked = self.on_apply_selected_lut
        on.BtnPrevLut.Clicked = lambda ev: self._step_lut(-1)
        on.BtnNextLut.Clicked = lambda ev: self._step_lut(1)
        on.BtnClearNode12.Clicked = self.on_clear_node12

        for chk_id in ("ChkNR", "ChkHalation", "ChkGlow", "ChkVignette", "ChkBlur", "ChkHSL", "ChkTone", "ChkLutOn"):
            getattr(on, chk_id).Clicked = self.on_toggle_checks

        for lock_id in ("ChkLockWB", "ChkLockExp", "ChkLockCon", "ChkLockSat", "ChkLockHSL", "ChkLockTone", "ChkLockLut"):
            getattr(on, lock_id).Clicked = self.on_lock_checks

        on.BtnRunSync.Clicked = self.on_run_selective_sync
        on.BtnSavePreset.Clicked = self.on_save_preset
        on.BtnLoadPreset.Clicked = self.on_load_preset
        on.BtnDeletePreset.Clicked = self.on_delete_preset
        on.BtnRunDiag.Clicked = self.run_diagnostics

    def run(self):
        self.dlg.Show()
        self.disp.RunLoop()
        self.dlg.Hide()


def launch_cutflow_panel():
    res, fus, bmd_obj = acquire_resolve_context()
    if not res or not fus or not bmd_obj:
        print("[CutFlow Studio] Launch this script from inside DaVinci Resolve 21 Studio (Workspace -> Scripts).")
        return
    panel = CutFlowPanelApp(res, fus, bmd_obj)
    panel.run()



# ==============================================================================
# ENTRY POINT (AUTO-LAUNCH INSIDE DAVINCI RESOLVE WORKSPACE -> SCRIPTS)
# ==============================================================================
if __name__ == "__main__":
    launch_cutflow_panel()
else:
    launch_cutflow_panel()
