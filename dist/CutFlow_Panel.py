#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
================================================================================
CutFlow Studio v1.3.2 - All-in-One 12-Node CST, Native Photo Album & CopyCat Preset
Target Host : DaVinci Resolve 21 Studio (Photo Page & Color Page, Non-App Store)
Generated   : 2026-12-10 20:47:04
Repository  : https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve
================================================================================
"""


# ==============================================================================
# MODULE: src/core/constants.py
# ==============================================================================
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



# ==============================================================================
# MODULE: src/core/lut_catalog.py
# ==============================================================================
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.3.0 - Multi-Grid CutFlow_xxxxxx .cube LUT Catalog & Oklab Matcher
Supports 16^3, 32^3, 33^3, and 64^3 .cube files as well as negative/unclipped domains.
"""

import os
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


class LutCatalog:
    """Indexes all 13 categories / 101+ CutFlow_xxxxxx .cube LUTs and supports Oklab visual matching."""

    def __init__(self, extra_roots=None):
        self.categories = {}
        self.category_labels = {}
        self.all_entries = []
        self.root_dir = self._detect_lut_root(extra_roots)
        self._fingerprint_cache_path = os.path.join(STATE_CACHE_DIR, "lut_fingerprints_v3.json")
        self._fingerprints = None
        self.refresh()

    @staticmethod
    def _has_cutflow_named_luts(path):
        if not path or not os.path.isdir(path):
            return False
        try:
            for cat_name in os.listdir(path):
                cat_dir = os.path.join(path, cat_name)
                if not os.path.isdir(cat_dir):
                    continue
                for fname in os.listdir(cat_dir):
                    if fname.lower().endswith(".cube") and fname.startswith("CutFlow_"):
                        with open(os.path.join(cat_dir, fname), "r", encoding="utf-8", errors="ignore") as f:
                            f.read(64)
                        return True
        except Exception:
            return False
        return False

    @staticmethod
    def _is_readable_lut_root(path):
        if not path or not os.path.isdir(path):
            return False
        try:
            for cat_name in os.listdir(path):
                cat_dir = os.path.join(path, cat_name)
                if not os.path.isdir(cat_dir):
                    continue
                for fname in os.listdir(cat_dir):
                    if fname.lower().endswith(".cube"):
                        with open(os.path.join(cat_dir, fname), "r", encoding="utf-8", errors="ignore") as f:
                            f.read(64)
                        return True
        except Exception:
            return False
        return False

    def _detect_lut_root(self, extra_roots=None):
        candidates = []
        if extra_roots:
            candidates.extend(extra_roots)
        candidates.append(INSTALLED_CUTFLOW_LUT_DIR)
        candidates.append(os.path.join(USER_WORK_DIR, "CutFlow_LUTs"))
        repo_dir = _repo_fallback_lut_dir()
        if repo_dir:
            candidates.append(repo_dir)
        # Prefer root that already contains the updated CutFlow_xxxxxx.cube template names
        for path in candidates:
            if self._has_cutflow_named_luts(path):
                return path
        for path in candidates:
            if self._is_readable_lut_root(path):
                return path
        return INSTALLED_CUTFLOW_LUT_DIR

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
                if not stem.startswith("CutFlow_"):
                    stem = os.path.splitext(format_cutflow_lut_filename(fname))[0]
                short_title = stem[len("CutFlow_"):].replace("_", " ").strip() or stem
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

        # Also index user-saved CutFlow_xxxxxx.cube presets so they appear immediately in Tab 4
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
                if not stem.startswith("CutFlow_"):
                    stem = os.path.splitext(format_cutflow_lut_filename(fname))[0]
                short_title = stem[len("CutFlow_"):].replace("_", " ").strip() or stem
                entry = {
                    "category": "14_Custom_CutFlow",
                    "category_label": CATEGORY_FRIENDLY_NAMES.get("14_Custom_CutFlow", "LUT Saya (Custom)"),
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
            self.categories["14_Custom_CutFlow"] = custom_items
            self.category_labels["14_Custom_CutFlow"] = CATEGORY_FRIENDLY_NAMES.get(
                "14_Custom_CutFlow", "LUT Saya (Custom)"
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
        """Match a string returned by Graph.GetLUT(12) back to a catalog item (supports legacy & CutFlow_ names)."""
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
        """Rank all 101 built-in CutFlow_xxxxxx LUTs by weighted Oklab perceptual distance."""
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
# [Bundled internal import omitted]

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



# ==============================================================================
# MODULE: src/color_engine/copy_param_solver.py
# ==============================================================================
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.3.0 - DWG Pipeline-Aware CopyCat Preset Solver & Filmic Residual LUT Baker

Upgrades in v1.3.0:
1. Exact sRGB-in / sRGB-out symmetry for Photo Album Copy Preset (`out_srgb=True`), eliminating
   2.4 vs sRGB toe gamma drift on still photos.
2. Standardized `CutFlow_xxxxxx.cube` naming and `TITLE` header on generated residual LUTs.
3. Pocket Grade / CopyCat-style `recipe_summary` readout so beginners immediately see which
   sliders (WB, Exposure, Contrast, Tone, HSL, LUT) were populated and can tweak them live.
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
        raise RuntimeError("Library 'numpy' dan 'pillow' belum terpasang di Python DaVinci Resolve.")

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
            f.write("# CutFlow Studio v1.3 - Post-CST Rec.709 / sRGB Creative Residual (Node 12)\n")
            f.write(f"LUT_3D_SIZE {lut_size}\n")
            f.write("DOMAIN_MIN 0.0 0.0 0.0\n")
            f.write("DOMAIN_MAX 1.0 1.0 1.0\n\n")
            lines = [f"{r:.6f} {g:.6f} {b:.6f}\n" for r, g, b in out_grid]
            f.writelines(lines)
        written_cube = out_residual_cube_path

    # Build beginner-friendly CopyCat recipe summary
    active_hsl_names = []
    ch_label_map = {k: lbl.split("(")[0].strip() for k, lbl in HSL_CHANNELS}
    for ch_k, ch_vals in (params.get("hsl") or {}).items():
        mag = abs(ch_vals.get("h", 0)) + abs(ch_vals.get("s", 0)) + abs(ch_vals.get("l", 0))
        if mag >= 8:
            active_hsl_names.append((mag, ch_label_map.get(ch_k, ch_k)))
    active_hsl_names.sort(reverse=True)
    hsl_tag = ", ".join(nm for _, nm in active_hsl_names[:2]) if active_hsl_names else "Netral"

    lut_tag = "Tanpa LUT"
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
    Bake the active clip's post-CST look (Nodes 03..10 + optional Node 12 LUT) into a standalone
    33^3 `CutFlow_xxxxxx.cube` file so users can save any manual or CopyCat grade as a LUT!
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
        f.write("# CutFlow Studio v1.3 - Saved CutFlow_xxxxxx 3D LUT\n")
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
CutFlow Studio v1.3.2 - Native DaVinci Resolve 21 Photo Album Driver (Crash-Free Edition)
Creates, appends to, and opens genuine DaVinci Resolve `Photo Album` items (`Sm2MpPhotoAlbumClip`,
with the stacked-photos Photo Album badge — NEVER a `Timeline`!), matching Resolve's native workflow:
  1. Direct Resolve Scripting API (`CreatePhotoAlbumFromClips` / `AddPhotos`) when exposed (21.1.2+)
  2. Pure-stdlib 64-bit Windows UI Automation (`UIAutomationCore.dll` -> Resolve Qt5 UIA provider):
     - Supports ALL Media Pool view modes: Thumbnail/Filmstrip View (`mediaPoolClipThumbViewWidget`),
       List/Metadata View (`mediaPoolClipView`), and `UiQMediaPoolClipViewContainer` (`frameClipViewContainer`).
     - Automatic multi-photo selection when user hasn't pre-selected photos (`mp.SetSelectedClip` + `Ctrl+A`
       or `Shift+Arrow` verified live via `mp.GetSelectedClips()`), or preserves user's manual selection.
     - Triggers `Create New Photo Album Using Selected Clips...` -> `New Photo Album` (`UiPhotoNewPhotoAlbumDlg`:
       `lineEditName` + `btnCreate`) or `Add Photo(s) to Album` -> `<AlbumName>`, then automatically opens/activates
       the Photo Album (`Open Album`) so photo grading works immediately.
     - ZERO off-screen window hiding (`-3200` removed) and ZERO `VK_ESCAPE` calls (never triggers `QDialog::reject()`
       force-close on CutFlow's `UIManager` window!).
"""

import os
import time
import ctypes
import platform
import subprocess


# ==============================================================================
# WINDOWS PURE-STDLIB CTYPES UI AUTOMATION + INPUT HELPERS (64-BIT HARDENED)
# ==============================================================================
if platform.system() == "Windows":
    from ctypes import wintypes

    _user32 = ctypes.windll.user32
    _kernel32 = ctypes.windll.kernel32
    _ole32 = ctypes.windll.ole32
    _oleaut32 = ctypes.windll.oleaut32

    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    # Explicit 64-bit argtypes/restypes prevent 32-bit pointer/HWND truncation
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
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]
    _user32.SetWindowPos.restype = wintypes.BOOL
    _user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    _user32.SetForegroundWindow.restype = wintypes.BOOL
    _user32.GetForegroundWindow.argtypes = []
    _user32.GetForegroundWindow.restype = wintypes.HWND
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
        wintypes.HANDLE,
        wintypes.DWORD,
        ctypes.c_wchar_p,
        ctypes.POINTER(wintypes.DWORD),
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

    # UIA Property & Pattern Constants
    _UIA_ControlTypePropertyId = 30003
    _UIA_NamePropertyId = 30005
    _UIA_AutomationIdPropertyId = 30011
    _UIA_ClassNamePropertyId = 30012

    _UIA_InvokePatternId = 10000
    _UIA_ValuePatternId = 10002
    _UIA_ExpandCollapsePatternId = 10005
    _UIA_SelectionItemPatternId = 10010

    _UIA_ButtonControlTypeId = 50000
    _UIA_EditControlTypeId = 50004
    _UIA_MenuControlTypeId = 50009
    _UIA_MenuItemControlTypeId = 50011

    _TreeScope_Children = 2
    _TreeScope_Descendants = 4

    _INPUT_MOUSE = 0
    _INPUT_KEYBOARD = 1
    _KEYEVENTF_KEYUP = 0x0002
    _KEYEVENTF_UNICODE = 0x0004
    _MOUSEEVENTF_LEFTDOWN = 0x0002
    _MOUSEEVENTF_LEFTUP = 0x0004
    _MOUSEEVENTF_RIGHTDOWN = 0x0008
    _MOUSEEVENTF_RIGHTUP = 0x0010

    # NOTE: VK_ESCAPE is intentionally omitted so we NEVER send Escape to CutFlow's QDialog!
    _VK_BACK = 0x08
    _VK_RETURN = 0x0D
    _VK_SHIFT = 0x10
    _VK_CONTROL = 0x11
    _VK_LEFT = 0x25
    _VK_RIGHT = 0x27
    _VK_DOWN = 0x28
    _VK_APPS = 0x5D
    _VK_F10 = 0x79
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

    def _tap_vk(vk_code):
        _send_vk(vk_code, False)
        time.sleep(0.008)
        _send_vk(vk_code, True)

    def _send_chord(mod_vk, key_vk):
        _send_vk(mod_vk, False)
        time.sleep(0.01)
        _tap_vk(key_vk)
        time.sleep(0.01)
        _send_vk(mod_vk, True)

    def _type_unicode_text(text):
        """Send exact Unicode characters via KEYEVENTF_UNICODE without touching user Clipboard."""
        s = str(text or "")
        if not s:
            return
        arr_type = _INPUT * (len(s) * 2)
        events = arr_type()
        idx = 0
        for ch in s:
            code = ord(ch)
            events[idx].type = _INPUT_KEYBOARD
            events[idx].u.ki.wVk = 0
            events[idx].u.ki.wScan = code
            events[idx].u.ki.dwFlags = _KEYEVENTF_UNICODE
            idx += 1
            events[idx].type = _INPUT_KEYBOARD
            events[idx].u.ki.wVk = 0
            events[idx].u.ki.wScan = code
            events[idx].u.ki.dwFlags = _KEYEVENTF_UNICODE | _KEYEVENTF_KEYUP
            idx += 1
        _user32.SendInput(idx, ctypes.byref(events), ctypes.sizeof(_INPUT))

    def _mouse_click_at(x, y, right=False, double=False, ctrl=False, restore_cursor=True):
        orig = wintypes.POINT()
        _user32.GetCursorPos(ctypes.byref(orig))
        _user32.SetCursorPos(int(x), int(y))
        time.sleep(0.025)

        if ctrl:
            _send_vk(_VK_CONTROL, False)
            time.sleep(0.01)

        try:
            down_flag = _MOUSEEVENTF_RIGHTDOWN if right else _MOUSEEVENTF_LEFTDOWN
            up_flag = _MOUSEEVENTF_RIGHTUP if right else _MOUSEEVENTF_LEFTUP

            clicks = 2 if double else 1
            for i in range(clicks):
                inp_d = _INPUT()
                inp_d.type = _INPUT_MOUSE
                inp_d.u.mi.dwFlags = down_flag
                inp_u = _INPUT()
                inp_u.type = _INPUT_MOUSE
                inp_u.u.mi.dwFlags = up_flag
                _user32.SendInput(1, ctypes.byref(inp_d), ctypes.sizeof(_INPUT))
                time.sleep(0.016)
                _user32.SendInput(1, ctypes.byref(inp_u), ctypes.sizeof(_INPUT))
                if i + 1 < clicks:
                    time.sleep(0.045)
        finally:
            if ctrl:
                time.sleep(0.01)
                _send_vk(_VK_CONTROL, True)

        if restore_cursor:
            time.sleep(0.03)
            _user32.SetCursorPos(orig.x, orig.y)

    class _WinUIASession:
        """Lightweight pure-ctypes COM wrapper around Windows IUIAutomation."""

        def __init__(self):
            hr_init = _ole32.CoInitialize(None)
            self._need_uninit = hr_init in (0, 1)  # S_OK or S_FALSE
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

        def create_str_cond(self, prop_id, text_val):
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
                )(self.uia, int(prop_id), ctypes.byref(var), ctypes.byref(cond))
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

        def find_first(self, parent_ptr, scope, cond_ptr):
            if not parent_ptr or not parent_ptr.value or not cond_ptr or not cond_ptr.value:
                return ctypes.c_void_p()
            el = ctypes.c_void_p()
            _vtable_call(
                parent_ptr,
                5,
                ctypes.c_long,
                ctypes.c_int,
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_void_p),
            )(parent_ptr, int(scope), cond_ptr, ctypes.byref(el))
            return el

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

        def get_auto_id(self, el_ptr):
            return self._bstr_slot(el_ptr, 29)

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

        @staticmethod
        def set_focus(el_ptr):
            if not el_ptr or not el_ptr.value:
                return False
            return _vtable_call(el_ptr, 3, ctypes.c_long)(el_ptr) == 0

        @staticmethod
        def _get_pattern(el_ptr, pattern_id):
            if not el_ptr or not el_ptr.value:
                return ctypes.c_void_p()
            pat = ctypes.c_void_p()
            hr = _vtable_call(el_ptr, 16, ctypes.c_long, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p))(
                el_ptr, int(pattern_id), ctypes.byref(pat)
            )
            if hr != 0:
                return ctypes.c_void_p()
            return pat

        def invoke(self, el_ptr):
            pat = self._get_pattern(el_ptr, _UIA_InvokePatternId)
            if not pat.value:
                return False
            try:
                return _vtable_call(pat, 3, ctypes.c_long)(pat) == 0
            finally:
                _com_release(pat)

        def set_value_str(self, el_ptr, text_val):
            pat = self._get_pattern(el_ptr, _UIA_ValuePatternId)
            if not pat.value:
                return False
            bstr = _oleaut32.SysAllocString(str(text_val))
            try:
                return _vtable_call(pat, 3, ctypes.c_long, ctypes.c_void_p)(pat, bstr) == 0
            finally:
                if bstr:
                    _oleaut32.SysFreeString(bstr)
                _com_release(pat)

        def expand(self, el_ptr):
            pat = self._get_pattern(el_ptr, _UIA_ExpandCollapsePatternId)
            if not pat.value:
                return False
            try:
                return _vtable_call(pat, 3, ctypes.c_long)(pat) == 0
            finally:
                _com_release(pat)

        def select_item(self, el_ptr, add=False):
            pat = self._get_pattern(el_ptr, _UIA_SelectionItemPatternId)
            if not pat.value:
                return False
            try:
                slot = 4 if add else 3
                return _vtable_call(pat, slot, ctypes.c_long)(pat) == 0
            finally:
                _com_release(pat)

        def is_item_selected(self, el_ptr):
            pat = self._get_pattern(el_ptr, _UIA_SelectionItemPatternId)
            if not pat.value:
                return False
            try:
                out = ctypes.c_int()
                if _vtable_call(pat, 6, ctypes.c_long, ctypes.POINTER(ctypes.c_int))(pat, ctypes.byref(out)) == 0:
                    return bool(out.value)
                return False
            finally:
                _com_release(pat)

    def _find_resolve_and_cutflow_hwnds():
        """Return (resolve_main_hwnd, resolve_pid, cutflow_hwnds)."""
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
        """
        NEVER hides or moves CutFlow Studio off-screen!
        Only if CutFlow Studio was dragged directly on top of the Media Pool thumbnail click target,
        slides CutFlow Studio gently to the upper-right of the visible screen so clicks hit Media Pool cleanly.
        """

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
                overlaps = not (rc.right < al - 12 or rc.left > ar + 12 or rc.bottom < at - 12 or rc.top > ab + 12)
                if overlaps:
                    w = rc.right - rc.left
                    h_px = rc.bottom - rc.top
                    safe_x = max(40, screen_w - w - 36)
                    safe_y = max(48, min(rc.top, 140))
                    self._saved.append((h, rc.left, rc.top, w, h_px))
                    _user32.SetWindowPos(h, 0, safe_x, safe_y, w, h_px, 0x0014)  # SWP_NOACTIVATE | SWP_NOZORDER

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


# ==============================================================================
# WINDOWS NATIVE PHOTO ALBUM UI AUTOMATION WORKFLOW (THUMBNAIL + LIST VIEW)
# ==============================================================================
# Ordered from most-specific inner view to outer clip view container in Resolve 21:
_MEDIA_POOL_CLIP_VIEW_CANDIDATES = (
    ("mediaPoolClipThumbViewWidget", "thumb"),       # Thumbnail / Filmstrip View (default in Resolve 21!)
    ("mediaPoolClipView", "list"),                   # List / Metadata Table View
    ("mediaPoolClipThumbViewFrame", "thumb"),        # Thumbnail View parent frame
    ("frameClipViewContainer", "thumb"),             # UiQMediaPoolClipViewContainer (clip area below breadcrumb)
    ("frameMediaPoolClipViewContainer", "outer"),    # Outer container (includes 28px breadcrumb header at top)
)


def _find_visible_clip_view_win(sess, win_el):
    """
    Return (clip_view_element, view_mode) for the currently visible Media Pool clip area.
    Supports both Thumbnail View (`mediaPoolClipThumbViewWidget`) and List View (`mediaPoolClipView`).
    """
    for auto_id, mode in _MEDIA_POOL_CLIP_VIEW_CANDIDATES:
        cond = sess.create_str_cond(_UIA_AutomationIdPropertyId, auto_id)
        try:
            views = sess.find_all(win_el, _TreeScope_Descendants, cond)
        finally:
            _com_release(cond)

        best = ctypes.c_void_p()
        best_area = 0
        for v in views:
            l, t, r, b = sess.get_rect(v)
            w, h = r - l, b - t
            if not sess.is_offscreen(v) and w >= 80 and h >= 48 and (w * h) > best_area:
                if best.value:
                    _com_release(best)
                best = v
                best_area = w * h
            else:
                _com_release(v)
        if best.value:
            return best, mode

    return ctypes.c_void_p(), ""


def _effective_clip_view_rect(sess, clip_view_el, view_mode, dpi_scale):
    l, t, r, b = sess.get_rect(clip_view_el)
    if view_mode == "outer":
        t = min(b - 20, t + int(28 * dpi_scale))
    return l, t, r, b


def _compute_tile_center_px(vl, vt, vr, vb, view_mode, idx_in_bin, dpi_scale):
    """Compute DPI-accurate pixel center of item `idx_in_bin` in Thumbnail View or List View."""
    s = max(0.85, float(dpi_scale))
    idx = max(0, int(idx_in_bin))
    if view_mode == "list":
        # QTreeView / List View: ~22px column header + ~21px per row at 100% DPI
        cx = min(vr - 20, vl + int(56 * s))
        cy = min(vb - 12, vt + int((34 + idx * 21) * s))
        return cx, cy

    # Thumbnail View (`mediaPoolClipThumbViewWidget`), calibrated against Resolve 21 at 100%..200% DPI:
    # Left margin ~12px, top margin ~15px, default tile width ~66px + 11px gap (pitch ~77px), row pitch ~64px
    usable_w = max(80, (vr - vl) - int(20 * s))
    pitch_x = max(56, int(77 * s))
    pitch_y = max(48, int(64 * s))
    cols = max(1, usable_w // pitch_x)
    col_i = idx % cols
    row_i = idx // cols
    cx = min(vr - 18, vl + int(42 * s) + col_i * pitch_x)
    cy = min(vb - 16, vt + int(36 * s) + row_i * pitch_y)
    return cx, cy


def _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale):
    """
    Dismiss any open Resolve popup QMenu WITHOUT ever pressing VK_ESCAPE!
    Clicks the inert breadcrumb header label right above the Media Pool clip area.
    """
    safe_x = vl + int(44 * dpi_scale)
    safe_y = max(10, vt - int(12 * dpi_scale))
    _mouse_click_at(safe_x, safe_y, right=False, restore_cursor=True)
    time.sleep(0.03)


def _find_open_resolve_qmenus_win(sess, resolve_pid):
    """Find visible Qt popup QMenu elements belonging to Resolve.exe."""
    root = sess.root_element()
    menus = []
    try:
        top_children = sess.find_all(root, _TreeScope_Children, sess.true_cond)
        for ch in top_children:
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


def _release_el_list(items):
    seen = set()
    for it in (items or []):
        if it and getattr(it, "value", None) and it.value not in seen:
            seen.add(it.value)
            _com_release(it)


def _find_menu_item_in_qmenus_win(sess, menus, match_fn):
    for m in menus:
        descendants = sess.find_all(m, _TreeScope_Descendants, sess.true_cond)
        found = ctypes.c_void_p()
        for d in descendants:
            if not found.value:
                nm = (sess.get_name(d) or "").strip()
                if nm and sess.is_enabled(d) and match_fn(nm):
                    found = d
                    continue
            _com_release(d)
        if found.value:
            return found
    return ctypes.c_void_p()


def _find_new_photo_album_dialog_win(sess, resolve_pid, win_el):
    """
    Locate `UiPhotoNewPhotoAlbumDlg` ('New Photo Album') -> (dlg_el, line_edit_el, btn_create_el).
    Matches both by Qt AutomationId (`lineEditName` + `btnCreate`) and by Dialog Title/ControlType fallback!
    """
    search_roots = []
    root = sess.root_element()
    try:
        for ch in sess.find_all(root, _TreeScope_Children, sess.true_cond):
            if sess.get_pid(ch) == resolve_pid and not sess.is_offscreen(ch):
                search_roots.append(ch)
            else:
                _com_release(ch)
    finally:
        _com_release(root)

    cond_edit = sess.create_str_cond(_UIA_AutomationIdPropertyId, "lineEditName")
    cond_btn = sess.create_str_cond(_UIA_AutomationIdPropertyId, "btnCreate")
    try:
        # 1. Exact AutomationId lookup across top-level Resolve dialogs
        for sr in search_roots:
            ed = sess.find_first(sr, _TreeScope_Descendants, cond_edit)
            bt = sess.find_first(sr, _TreeScope_Descendants, cond_btn)
            if ed.value and bt.value:
                for other in search_roots:
                    if other.value != sr.value:
                        _com_release(other)
                return sr, ed, bt
            _com_release(ed)
            _com_release(bt)

        # 2. Title / ClassName fallback ('New Photo Album' / 'UiPhotoNewPhotoAlbumDlg')
        for sr in search_roots:
            title = (sess.get_name(sr) or "").strip().lower()
            cls = (sess.get_class_name(sr) or "").strip()
            aid = (sess.get_auto_id(sr) or "").strip()
            if "photo album" in title or "PhotoNewPhotoAlbum" in cls or "PhotoNewPhotoAlbum" in aid:
                ed_candidate = ctypes.c_void_p()
                bt_candidate = ctypes.c_void_p()
                for d in sess.find_all(sr, _TreeScope_Descendants, sess.true_cond):
                    ct = sess.get_control_type(d)
                    d_cls = sess.get_class_name(d)
                    d_nm = (sess.get_name(d) or "").strip().lower()
                    if not ed_candidate.value and (ct == _UIA_EditControlTypeId or "QLineEdit" in d_cls):
                        ed_candidate = d
                        continue
                    if not bt_candidate.value and (ct == _UIA_ButtonControlTypeId or "QPushButton" in d_cls) and d_nm == "create":
                        bt_candidate = d
                        continue
                    _com_release(d)
                if ed_candidate.value and bt_candidate.value:
                    for other in search_roots:
                        if other.value != sr.value:
                            _com_release(other)
                    return sr, ed_candidate, bt_candidate
                _com_release(ed_candidate)
                _com_release(bt_candidate)

        # 3. Direct descendant check on main Resolve window
        ed = sess.find_first(win_el, _TreeScope_Descendants, cond_edit)
        bt = sess.find_first(win_el, _TreeScope_Descendants, cond_btn)
        if ed.value and bt.value:
            _release_el_list(search_roots)
            return ctypes.c_void_p(), ed, bt
        _com_release(ed)
        _com_release(bt)
    finally:
        _com_release(cond_edit)
        _com_release(cond_btn)

    _release_el_list(search_roots)
    return ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p()


def _match_clip_ui_items_win(sess, clip_view_el, target_names):
    """Find child UIA items inside clip_view_el matching target clip names/stems."""
    stems = []
    for nm in target_names:
        s = str(nm or "").strip()
        if s:
            stems.append((s.lower(), os.path.splitext(s)[0].lower()))

    children = sess.find_all(clip_view_el, _TreeScope_Descendants, sess.true_cond)
    matched = []
    selected_any = []
    for ch in children:
        l, t, r, b = sess.get_rect(ch)
        w, h = r - l, b - t
        if sess.is_offscreen(ch) or w < 16 or h < 14 or w > 900 or h > 450:
            _com_release(ch)
            continue
        ui_nm = (sess.get_name(ch) or "").strip().lower()
        ui_clean = ui_nm.rstrip(".")
        is_sel = sess.is_item_selected(ch)
        is_hit = False
        if ui_nm:
            for full_low, stem_low in stems:
                if (
                    ui_nm == full_low
                    or ui_nm == stem_low
                    or full_low.startswith(ui_clean)
                    or stem_low.startswith(ui_clean)
                    or ui_nm.startswith(stem_low)
                ) and len(ui_clean) >= 3:
                    is_hit = True
                    break
        if is_hit:
            matched.append(ch)
            if is_sel:
                selected_any.append(ch)
        elif is_sel:
            selected_any.append(ch)
        else:
            _com_release(ch)
    return matched, selected_any


def _mp_item_key(it):
    if not it:
        return ""
    for fn in ("GetMediaId", "GetUniqueId", "GetName"):
        if hasattr(it, fn):
            try:
                v = getattr(it, fn)()
                if v:
                    return str(v)
            except Exception:
                pass
    return ""


def _get_selected_keys(mp):
    if not mp or not hasattr(mp, "GetSelectedClips"):
        return set()
    try:
        return {_mp_item_key(x) for x in (mp.GetSelectedClips() or []) if _mp_item_key(x)}
    except Exception:
        return set()


def _index_of_item_in_folder(target_item, folder_clips):
    t_key = _mp_item_key(target_item)
    t_name = ""
    try:
        t_name = str(target_item.GetName() or "")
    except Exception:
        pass
    for idx, fc in enumerate(folder_clips or []):
        if (t_key and _mp_item_key(fc) == t_key) or (t_name and str(getattr(fc, "GetName", lambda: "")() or "") == t_name):
            return idx
    return 0


def _ensure_photos_selected_and_open_menu_win(
    sess,
    resolve_hwnd,
    resolve_pid,
    clip_view_el,
    view_mode,
    vl,
    vt,
    vr,
    vb,
    dpi_scale,
    photo_items,
    photo_names,
    folder_clips,
    mp,
    user_had_selection,
):
    """
    1. Ensures target imported photos are genuinely selected in Resolve's Media Pool (verified via `mp.GetSelectedClips()`).
    2. Opens Resolve's clip context menu (`Create New Photo Album Using Selected Clips...` / `Add Photo(s) to Album`)
       without clearing multi-photo selection and WITHOUT ever pressing VK_ESCAPE!
    """
    target_keys = {_mp_item_key(x) for x in (photo_items or []) if _mp_item_key(x)}
    all_folder_keys = {_mp_item_key(x) for x in (folder_clips or []) if _mp_item_key(x)}
    only_target_photos_in_bin = bool(target_keys) and (len(all_folder_keys) == len(target_keys)) and (all_folder_keys == target_keys)

    matched_els, selected_els = _match_clip_ui_items_win(sess, clip_view_el, photo_names)
    tile0_x, tile0_y = _compute_tile_center_px(vl, vt, vr, vb, view_mode, 0, dpi_scale)
    first_idx = _index_of_item_in_folder(photo_items[0], folder_clips) if photo_items else 0
    first_x, first_y = _compute_tile_center_px(vl, vt, vr, vb, view_mode, first_idx, dpi_scale)

    try:
        cur_sel_keys = _get_selected_keys(mp)

        # --- STEP 1: SELECT TARGET PHOTOS IF NOT YET SELECTED ---
        if not user_had_selection or not (cur_sel_keys & target_keys):
            if len(photo_items) == 1:
                # Single photo: select directly via Resolve API + focus Media Pool
                if hasattr(mp, "SetSelectedClip"):
                    try:
                        mp.SetSelectedClip(photo_items[0])
                    except Exception:
                        pass
                if _get_selected_keys(mp) != target_keys:
                    _mouse_click_at(first_x, first_y, right=False, restore_cursor=True)
                    time.sleep(0.03)
            elif only_target_photos_in_bin:
                # Most common workflow (matching Video_Project_2.mp4 00:13!):
                # All items in current bin are photos -> click Tile 0 to focus Media Pool + Ctrl+A selects all photos!
                _mouse_click_at(tile0_x, tile0_y, right=False, restore_cursor=True)
                time.sleep(0.035)
                _send_chord(_VK_CONTROL, _VK_A)
                time.sleep(0.05)
                if len(_get_selected_keys(mp)) < len(target_keys) and matched_els:
                    sess.select_item(matched_els[0], add=False)
                    for extra_el in matched_els[1:]:
                        sess.select_item(extra_el, add=True)
            else:
                # Mixed bin (photos + existing Photo Album / Timeline / video): select ONLY target photos!
                if matched_els:
                    sess.select_item(matched_els[0], add=False)
                    for extra_el in matched_els[1:]:
                        sess.select_item(extra_el, add=True)

                if (_get_selected_keys(mp) & target_keys) != target_keys:
                    # Focus Media Pool clip view, anchor on photo_items[0] via API, then extend with Shift+Arrow or Ctrl+Click
                    _mouse_click_at(first_x, first_y, right=False, restore_cursor=True)
                    time.sleep(0.03)
                    if hasattr(mp, "SetSelectedClip"):
                        try:
                            mp.SetSelectedClip(photo_items[0])
                            time.sleep(0.025)
                        except Exception:
                            pass

                    arrow_vk = _VK_DOWN if view_mode == "list" else _VK_RIGHT
                    max_steps = min(len(folder_clips or []) + 2, len(photo_items) + 4, 60)
                    for _ in range(max(0, max_steps - 1)):
                        now_keys = _get_selected_keys(mp)
                        non_target = now_keys - target_keys
                        if non_target:
                            # Step back if we touched a container clip at the end
                            if arrow_vk == _VK_RIGHT:
                                _send_chord(_VK_SHIFT, _VK_LEFT)
                                time.sleep(0.025)
                            break
                        if target_keys.issubset(now_keys):
                            break
                        prev_len = len(now_keys)
                        _send_chord(_VK_SHIFT, arrow_vk)
                        time.sleep(0.025)
                        if len(_get_selected_keys(mp)) == prev_len:
                            break

                    # If photos were non-contiguous in a mixed bin, Ctrl-click remaining photo tile indices
                    still_missing = [it for it in photo_items if _mp_item_key(it) not in _get_selected_keys(mp)]
                    if still_missing and len(still_missing) <= 20:
                        for m_it in still_missing:
                            m_idx = _index_of_item_in_folder(m_it, folder_clips)
                            mx, my = _compute_tile_center_px(vl, vt, vr, vb, view_mode, m_idx, dpi_scale)
                            _mouse_click_at(mx, my, right=False, ctrl=True, restore_cursor=True)
                            time.sleep(0.025)

        # --- STEP 2: OPEN SELECTED CLIPS CONTEXT MENU ---
        cur_sel_keys = _get_selected_keys(mp)
        all_selected_in_bin = bool(all_folder_keys) and (len(cur_sel_keys) >= len(all_folder_keys))

        # Determine exact right-click points guaranteed to land ON a selected photo thumbnail/row
        candidate_pts = []
        if selected_els:
            sl, st, sr, sb = sess.get_rect(selected_els[0])
            if sr > sl and sb > st:
                candidate_pts.append(((sl + sr) // 2, (st + sb) // 2))
        if matched_els:
            ml, mt, mr, mb = sess.get_rect(matched_els[0])
            if mr > ml and mb > mt:
                candidate_pts.append(((ml + mr) // 2, (mt + mb) // 2))

        if all_selected_in_bin:
            # Every tile in the bin is selected -> Tile 0 is guaranteed selected regardless of sort order!
            candidate_pts.append((tile0_x, tile0_y))
        candidate_pts.append((first_x, first_y))
        candidate_pts.append((tile0_x, tile0_y))
        # Secondary zoom-tolerant point inside Tile 0 (works for small, medium, and large thumbnail zoom)
        candidate_pts.append((min(vr - 18, vl + int(32 * dpi_scale)), min(vb - 16, vt + int(28 * dpi_scale))))

        # If user pre-selected a partial subset of clips in Thumbnail View (no UIA child rects),
        # try Shift+F10 AFTER clicking inert Media Pool breadcrumb bar so Resolve.exe owns focus without touching selection!
        if user_had_selection and not all_selected_in_bin and not selected_els:
            _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
            sess.set_focus(clip_view_el)
            time.sleep(0.025)
            for key_fn in (lambda: _send_chord(_VK_SHIFT, _VK_F10), lambda: _tap_vk(_VK_APPS)):
                key_fn()
                deadline = time.time() + 0.22
                while time.time() < deadline:
                    time.sleep(0.035)
                    menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
                    if menus:
                        probe = _find_menu_item_in_qmenus_win(
                            sess,
                            menus,
                            lambda n: ("using selected" in n.lower()) or ("add photo" in n.lower()),
                        )
                        if probe.value:
                            _com_release(probe)
                            return menus
                        _release_el_list(menus)
                        _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
                        break

        # Primary: Direct DPI-accurate right-click on selected photo tile (exact manual flow from Video_Project_2.mp4!)
        seen_pts = set()
        for rx, ry in candidate_pts:
            pt = (int(rx), int(ry))
            if pt in seen_pts:
                continue
            seen_pts.add(pt)

            _user32.SetForegroundWindow(resolve_hwnd)
            _mouse_click_at(pt[0], pt[1], right=True, restore_cursor=True)

            menus = []
            deadline = time.time() + 0.38
            while time.time() < deadline:
                time.sleep(0.04)
                menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
                if menus:
                    break

            if menus:
                probe = _find_menu_item_in_qmenus_win(
                    sess,
                    menus,
                    lambda n: ("photo album" in n.lower()) or ("using selected" in n.lower()) or ("add photo" in n.lower()),
                )
                if probe.value:
                    _com_release(probe)
                    return menus
                # Right-click hit empty background menu instead of clip menu -> dismiss safely and try next tile point
                _release_el_list(menus)
                _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)

        return []
    finally:
        _release_el_list(matched_els + selected_els)


def _invoke_or_click_menu_item_win(sess, item_el):
    l, t, r, b = sess.get_rect(item_el)
    if sess.invoke(item_el):
        return True
    if r > l and b > t:
        cx, cy = (l + r) // 2, (t + b) // 2
        _mouse_click_at(cx, cy, right=False, restore_cursor=True)
        return True
    return False


def _activate_album_item_in_view_win(
    sess,
    resolve_hwnd,
    resolve_pid,
    clip_view_el,
    view_mode,
    vl,
    vt,
    vr,
    vb,
    dpi_scale,
    project,
    mp,
    album_name,
    album_mp_item=None,
):
    """
    Ensure `album_name` is opened as the active sequence (`project.GetCurrentTimeline()`),
    giving it the orange active checkmark badge so photo grading works immediately!
    """
    def _is_active():
        try:
            tl = project.GetCurrentTimeline()
            if tl and (tl.GetName() or "").strip() == album_name:
                return True
        except Exception:
            pass
        return False

    if _is_active():
        return True

    folder = mp.GetCurrentFolder() if mp else None
    folder_clips = (folder.GetClipList() or []) if folder else []
    if album_mp_item is None:
        for fc in folder_clips:
            try:
                if (fc.GetName() or "").strip() == album_name:
                    album_mp_item = fc
                    break
            except Exception:
                pass

    if album_mp_item is not None and hasattr(mp, "SetSelectedClip"):
        try:
            mp.SetSelectedClip(album_mp_item)
            time.sleep(0.03)
        except Exception:
            pass

    # Locate tile coordinate of the Photo Album item
    alb_x, alb_y = None, None
    matched, _ = _match_clip_ui_items_win(sess, clip_view_el, [album_name])
    try:
        if matched:
            l, t, r, b = sess.get_rect(matched[0])
            if r > l and b > t:
                alb_x, alb_y = (l + r) // 2, (t + b) // 2
    finally:
        _release_el_list(matched)

    if alb_x is None and album_mp_item is not None:
        alb_idx = _index_of_item_in_folder(album_mp_item, folder_clips)
        alb_x, alb_y = _compute_tile_center_px(vl, vt, vr, vb, view_mode, alb_idx, dpi_scale)

    if alb_x is not None and alb_y is not None:
        # 1. Right-click -> 'Open Album'
        _user32.SetForegroundWindow(resolve_hwnd)
        _mouse_click_at(alb_x, alb_y, right=True, restore_cursor=True)
        time.sleep(0.12)
        menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
        try:
            open_it = _find_menu_item_in_qmenus_win(
                sess,
                menus,
                lambda n: n.strip().lower() in ("open album", "open"),
            )
            if open_it.value:
                try:
                    _invoke_or_click_menu_item_win(sess, open_it)
                finally:
                    _com_release(open_it)
                deadline = time.time() + 0.5
                while time.time() < deadline:
                    if _is_active():
                        return True
                    time.sleep(0.05)
            elif menus:
                _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
        finally:
            _release_el_list(menus)

        # 2. Double-left-click fallback on the Photo Album tile
        if not _is_active():
            _mouse_click_at(alb_x, alb_y, right=False, double=True, restore_cursor=True)
            deadline = time.time() + 0.5
            while time.time() < deadline:
                if _is_active():
                    return True
                time.sleep(0.05)

    return _is_active()


def create_or_append_photo_album_win_uia(
    resolve,
    project,
    mp,
    album_name,
    photo_items,
    is_existing_album=False,
    user_had_selection=False,
    album_checker_fn=None,
):
    """
    Crash-free Windows native Photo Album driver for DaVinci Resolve 21:
    - Finds Media Pool in Thumbnail View (`mediaPoolClipThumbViewWidget`) OR List View (`mediaPoolClipView`).
    - Automatically selects imported photos if none were pre-selected, or preserves user's multi-selection.
    - Creates `Sm2MpPhotoAlbumClip` via `Create New Photo Album Using Selected Clips...` -> `New Photo Album`,
      or appends via `Add Photo(s) to Album`, and opens/activates the Photo Album immediately.
    - NEVER moves CutFlow off-screen and NEVER presses VK_ESCAPE.
    """
    if platform.system() != "Windows":
        return False, "Windows UIA driver hanya untuk Windows."

    try:
        with _DpiGuard():
            resolve_hwnd, resolve_pid, cutflow_hwnds = _find_resolve_and_cutflow_hwnds()
            if not resolve_hwnd:
                return False, "Jendela utama DaVinci Resolve tidak ditemukan."

            dpi_scale = _get_window_dpi_scale(resolve_hwnd)
            orig_page = None
            switched_to_media = False
            try:
                orig_page = resolve.GetCurrentPage()
            except Exception:
                orig_page = None

            with _WinUIASession() as sess:
                win_el = sess.element_from_hwnd(resolve_hwnd)
                if not win_el.value:
                    return False, "Gagal terhubung ke UI DaVinci Resolve."

                clip_view = ctypes.c_void_p()
                view_mode = ""
                try:
                    clip_view, view_mode = _find_visible_clip_view_win(sess, win_el)
                    if not clip_view.value:
                        # Media Pool panel is collapsed on current page -> open Media Page briefly where Media Pool is open
                        try:
                            resolve.OpenPage("media")
                            switched_to_media = True
                        except Exception:
                            pass
                        deadline = time.time() + 1.0
                        while time.time() < deadline and not clip_view.value:
                            time.sleep(0.08)
                            clip_view, view_mode = _find_visible_clip_view_win(sess, win_el)

                    if not clip_view.value:
                        return (
                            False,
                            "Buka panel Media Pool di DaVinci Resolve, lalu klik '+ Photo Album' kembali.",
                        )

                    vl, vt, vr, vb = _effective_clip_view_rect(sess, clip_view, view_mode, dpi_scale)
                    avoid_box = (vl, max(0, vt - int(24 * dpi_scale)), min(vr, vl + int(420 * dpi_scale)), min(vb, vt + int(240 * dpi_scale)))

                    with _SafeVisibleOverlapGuard(cutflow_hwnds, avoid_box):
                        folder = mp.GetCurrentFolder()
                        folder_clips = (folder.GetClipList() or []) if folder else []
                        photo_names = []
                        for it in photo_items:
                            try:
                                photo_names.append(it.GetName() or "")
                            except Exception:
                                pass

                        menus = _ensure_photos_selected_and_open_menu_win(
                            sess=sess,
                            resolve_hwnd=resolve_hwnd,
                            resolve_pid=resolve_pid,
                            clip_view_el=clip_view,
                            view_mode=view_mode,
                            vl=vl,
                            vt=vt,
                            vr=vr,
                            vb=vb,
                            dpi_scale=dpi_scale,
                            photo_items=photo_items,
                            photo_names=photo_names,
                            folder_clips=folder_clips,
                            mp=mp,
                            user_had_selection=user_had_selection,
                        )
                        if not menus:
                            return (
                                False,
                                "Gagal membuka menu Photo Album di Media Pool. Pastikan foto terlihat di Media Pool.",
                            )

                        try:
                            if not is_existing_album:
                                # --- CREATE NEW PHOTO ALBUM ---
                                create_item = _find_menu_item_in_qmenus_win(
                                    sess,
                                    menus,
                                    lambda n: ("create new photo album" in n.lower()) or (n.lower().strip(".") == "new photo album"),
                                )
                                if not create_item.value:
                                    _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
                                    return (
                                        False,
                                        "Menu 'Create New Photo Album Using Selected Clips...' tidak muncul. Pastikan yang dipilih adalah foto.",
                                    )
                                try:
                                    _invoke_or_click_menu_item_win(sess, create_item)
                                finally:
                                    _com_release(create_item)

                                # Wait for UiPhotoNewPhotoAlbumDlg ('New Photo Album')
                                dlg_el, edt_el, btn_el = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p()
                                deadline = time.time() + 1.5
                                while time.time() < deadline:
                                    time.sleep(0.05)
                                    dlg_el, edt_el, btn_el = _find_new_photo_album_dialog_win(sess, resolve_pid, win_el)
                                    if edt_el.value and btn_el.value:
                                        break

                                if not edt_el.value or not btn_el.value:
                                    return False, "Dialog 'New Photo Album' DaVinci Resolve tidak merespons."

                                try:
                                    # Enter album name cleanly via real Unicode keystrokes (fires both textEdited & textChanged)
                                    el_l, el_t, el_r, el_b = sess.get_rect(edt_el)
                                    sess.set_focus(edt_el)
                                    if el_r > el_l and el_b > el_t:
                                        _mouse_click_at((el_l + el_r) // 2, (el_t + el_b) // 2, right=False, restore_cursor=True)
                                    time.sleep(0.025)
                                    _send_chord(_VK_CONTROL, _VK_A)
                                    time.sleep(0.015)
                                    _tap_vk(_VK_BACK)
                                    time.sleep(0.015)
                                    _type_unicode_text(album_name)
                                    time.sleep(0.035)

                                    # Submit via btnCreate ('Create')
                                    bl, bt, br, bb = sess.get_rect(btn_el)
                                    invoked = sess.invoke(btn_el)
                                    if not invoked and br > bl and bb > bt:
                                        _mouse_click_at((bl + br) // 2, (bt + bb) // 2, right=False, restore_cursor=True)
                                    elif not invoked:
                                        _tap_vk(_VK_RETURN)

                                    time.sleep(0.07)
                                    # Confirm dialog closed; if still open, click Create button center or press Enter
                                    d2, e2, b2 = _find_new_photo_album_dialog_win(sess, resolve_pid, win_el)
                                    if e2.value:
                                        if br > bl and bb > bt:
                                            _mouse_click_at((bl + br) // 2, (bt + bb) // 2, right=False, restore_cursor=True)
                                        else:
                                            _tap_vk(_VK_RETURN)
                                    _com_release(d2)
                                    _com_release(e2)
                                    _com_release(b2)
                                finally:
                                    _com_release(dlg_el)
                                    _com_release(edt_el)
                                    _com_release(btn_el)

                                # Wait for the new Photo Album item to appear in Media Pool
                                deadline = time.time() + 1.5
                                created_mp_item = None
                                while time.time() < deadline:
                                    time.sleep(0.06)
                                    cur_f = mp.GetCurrentFolder()
                                    for c_it in ((cur_f.GetClipList() or []) if cur_f else []):
                                        try:
                                            if (c_it.GetName() or "").strip() == album_name:
                                                if album_checker_fn is None or album_checker_fn(c_it):
                                                    created_mp_item = c_it
                                                    break
                                        except Exception:
                                            pass
                                    if created_mp_item is not None:
                                        break

                                if created_mp_item is None:
                                    return (
                                        False,
                                        f"Photo Album '{album_name}' gagal dibuat (pastikan nama '{album_name}' belum dipakai).",
                                    )

                                # Ensure the newly created Photo Album is OPENED / ACTIVE immediately!
                                _activate_album_item_in_view_win(
                                    sess=sess,
                                    resolve_hwnd=resolve_hwnd,
                                    resolve_pid=resolve_pid,
                                    clip_view_el=clip_view,
                                    view_mode=view_mode,
                                    vl=vl,
                                    vt=vt,
                                    vr=vr,
                                    vb=vb,
                                    dpi_scale=dpi_scale,
                                    project=project,
                                    mp=mp,
                                    album_name=album_name,
                                    album_mp_item=created_mp_item,
                                )
                                return True, f"Photo Album '{album_name}' berhasil dibuat & dibuka ({len(photo_items)} foto)."

                            else:
                                # --- ADD SELECTED PHOTOS TO EXISTING PHOTO ALBUM ---
                                add_sub_item = _find_menu_item_in_qmenus_win(
                                    sess,
                                    menus,
                                    lambda n: ("add photo" in n.lower() and "album" in n.lower()),
                                )
                                if not add_sub_item.value:
                                    _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
                                    # Selected photos may already all belong to this Photo Album -> simply open/activate it!
                                    opened = _activate_album_item_in_view_win(
                                        sess=sess,
                                        resolve_hwnd=resolve_hwnd,
                                        resolve_pid=resolve_pid,
                                        clip_view_el=clip_view,
                                        view_mode=view_mode,
                                        vl=vl,
                                        vt=vt,
                                        vr=vr,
                                        vb=vb,
                                        dpi_scale=dpi_scale,
                                        project=project,
                                        mp=mp,
                                        album_name=album_name,
                                    )
                                    if opened:
                                        return True, f"Photo Album '{album_name}' dibuka & siap digrading."
                                    return (
                                        False,
                                        f"Menu 'Add Photo(s) to Album' tidak muncul. Pilih foto baru yang belum ada di '{album_name}'.",
                                    )
                                try:
                                    sess.expand(add_sub_item)
                                    al, at, ar, ab = sess.get_rect(add_sub_item)
                                    if ar > al and ab > at:
                                        _user32.SetCursorPos((al + ar) // 2, (at + ab) // 2)
                                    time.sleep(0.16)

                                    all_menus = _find_open_resolve_qmenus_win(sess, resolve_pid)
                                    try:
                                        target_alb_item = _find_menu_item_in_qmenus_win(
                                            sess,
                                            all_menus,
                                            lambda n: n.strip().lower() == album_name.strip().lower(),
                                        )
                                        if not target_alb_item.value:
                                            _dismiss_open_qmenus_safely_win(vl, vt, dpi_scale)
                                            return False, f"Photo Album '{album_name}' tidak ditemukan di daftar 'Add Photo(s) to Album'."
                                        try:
                                            _invoke_or_click_menu_item_win(sess, target_alb_item)
                                        finally:
                                            _com_release(target_alb_item)
                                    finally:
                                        _release_el_list(all_menus)
                                finally:
                                    _com_release(add_sub_item)

                                time.sleep(0.14)
                                _activate_album_item_in_view_win(
                                    sess=sess,
                                    resolve_hwnd=resolve_hwnd,
                                    resolve_pid=resolve_pid,
                                    clip_view_el=clip_view,
                                    view_mode=view_mode,
                                    vl=vl,
                                    vt=vt,
                                    vr=vr,
                                    vb=vb,
                                    dpi_scale=dpi_scale,
                                    project=project,
                                    mp=mp,
                                    album_name=album_name,
                                )
                                return True, f"+{len(photo_items)} foto ditambahkan ke Photo Album '{album_name}'."
                        finally:
                            _release_el_list(menus)
                finally:
                    _com_release(clip_view)
                    _com_release(win_el)
                    if switched_to_media and orig_page in ("photo", "color"):
                        try:
                            resolve.OpenPage(orig_page)
                        except Exception:
                            pass
    except Exception as exc:
        return False, f"Gagal menjalankan automasi Photo Album: {exc}"


def open_existing_photo_album_win_uia(resolve, project, mp, album_name):
    """Open/activate an existing Photo Album item in Media Pool without hiding CutFlow or sending Escape."""
    if platform.system() != "Windows":
        return False
    try:
        with _DpiGuard():
            resolve_hwnd, resolve_pid, cutflow_hwnds = _find_resolve_and_cutflow_hwnds()
            if not resolve_hwnd:
                return False
            dpi_scale = _get_window_dpi_scale(resolve_hwnd)
            with _WinUIASession() as sess:
                win_el = sess.element_from_hwnd(resolve_hwnd)
                if not win_el.value:
                    return False
                clip_view, view_mode = _find_visible_clip_view_win(sess, win_el)
                try:
                    if not clip_view.value:
                        return False
                    vl, vt, vr, vb = _effective_clip_view_rect(sess, clip_view, view_mode, dpi_scale)
                    avoid_box = (vl, max(0, vt - int(24 * dpi_scale)), min(vr, vl + int(420 * dpi_scale)), min(vb, vt + int(240 * dpi_scale)))
                    with _SafeVisibleOverlapGuard(cutflow_hwnds, avoid_box):
                        return _activate_album_item_in_view_win(
                            sess=sess,
                            resolve_hwnd=resolve_hwnd,
                            resolve_pid=resolve_pid,
                            clip_view_el=clip_view,
                            view_mode=view_mode,
                            vl=vl,
                            vt=vt,
                            vr=vr,
                            vb=vb,
                            dpi_scale=dpi_scale,
                            project=project,
                            mp=mp,
                            album_name=album_name,
                        )
                finally:
                    _com_release(clip_view)
                    _com_release(win_el)
    except Exception:
        return False


def create_photo_album_macos_applescript(album_name):
    """macOS System Events fallback for triggering Resolve's native New Photo Album dialog."""
    if platform.system() != "Darwin":
        return False, "AppleScript hanya tersedia di macOS."
    escaped = str(album_name).replace("\\", "\\\\").replace('"', '\\"')
    script = f'''
    tell application "DaVinci Resolve" to activate
    delay 0.15
    tell application "System Events"
        tell process "Resolve"
            keystroke "{escaped}"
            delay 0.05
            key code 36
        end tell
    end tell
    '''
    try:
        res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=4)
        if res.returncode == 0:
            return True, f"Photo Album '{album_name}' dibuat."
    except Exception:
        pass
    return False, "Gagal menjalankan automasi Photo Album di macOS."



# ==============================================================================
# MODULE: src/core/resolve_bridge.py
# ==============================================================================
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.3.2 - DaVinci Resolve 21 Studio API Bridge
Upgrades in v1.3.2:
- Genuine DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`) creation & `Add Photo(s) to Album`
  via native PhotoAlbum API + Qt Windows UI Automation driver (`photo_album_driver.py`) —
  NEVER creates a Timeline when user chooses Photo Album!
- Clean separation between `Photo Album` (stacked-photos clip type) and `Video Timeline` (`Sm2Timeline`).
- Native Pure-Python 12-Node .drx Generation (`build_cutflow_12node_drx`) with real ResolveFX
  `Color Space Transform` on Node 01 (`CST IN`) and Node 11 (`CST OUT`) + all 12 Node Labels.
"""

import os
import re
import json
import math
import shutil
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


class ResolveBridge:
    """Controller for CutFlow's 12-Node Atomic pipeline, Photo Albums, and Video Timelines."""

    LEGACY_ALBUM_PREFIX = "CutFlow Album - "

    def __init__(self, resolve_obj, lut_catalog=None):
        self.resolve = resolve_obj
        self.lut_catalog = lut_catalog
        self._lut_list_refreshed = False
        self._known_albums_path = os.path.join(STATE_CACHE_DIR, "known_photo_albums.json")
        self._known_albums = self._load_known_album_names()

    # --------------------------------------------------------------------------
    # Known Photo Album Name Registry (Tracks user-named Photo Albums cleanly)
    # --------------------------------------------------------------------------
    def _load_known_album_names(self):
        if os.path.exists(self._known_albums_path):
            try:
                with open(self._known_albums_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return set(str(x) for x in data if x)
            except Exception:
                pass
        return set()

    def _register_known_album_name(self, album_name):
        if not album_name:
            return
        self._known_albums.add(str(album_name))
        try:
            os.makedirs(STATE_CACHE_DIR, exist_ok=True)
            with open(self._known_albums_path, "w", encoding="utf-8") as f:
                json.dump(sorted(self._known_albums), f, indent=2)
        except Exception:
            pass

    # --------------------------------------------------------------------------
    # LUT Discovery & System LUT Readiness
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

    # --------------------------------------------------------------------------
    # Media Type & Native Resolve 21 PhotoAlbum Introspection Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _get_all_sm2timeline_names(project):
        """Return set of all Timeline (`Sm2Timeline`) names in the project (excludes `Sm2MpPhotoAlbumClip`)."""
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
        """
        Return True ONLY if `mp_item` is a genuine DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`),
        NEVER a `Timeline` (`Sm2MpTimelineClip`) or raw still/video media file.
        """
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
        if any(t in ctype for t in ("timeline", "compound", "multicam", "fusion", "generator", "title", "audio", "still", "video", "image")):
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
        # Container clip in MediaPool with no external file path and not in Sm2Timeline -> Sm2MpPhotoAlbumClip
        return bool(name and not fpath and ctype == "")

    @staticmethod
    def is_still_photo_mp_item(mp_item):
        if not mp_item:
            return False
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
        if not mp_item:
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
    def _is_container_mp_item(cls, mp_item, project=None, known_timeline_names=None):
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).lower()
            if any(k in ctype for k in ("timeline", "album", "compound", "multicam", "fusion")):
                return True
        except Exception:
            pass
        return cls.is_photo_album_mp_item(mp_item, project=project, known_timeline_names=known_timeline_names)

    @staticmethod
    def _has_native_photo_album_api(project, mp):
        return any(
            hasattr(obj, fn)
            for obj, fns in (
                (project, ("GetCurrentPhotoAlbum", "GetPhotoAlbumCount", "GetPhotoAlbumList", "CreatePhotoAlbum")),
                (mp, ("CreatePhotoAlbumFromClips", "CreatePhotoAlbum", "CreateEmptyPhotoAlbum")),
            )
            for fn in fns
            if obj is not None
        )

    @staticmethod
    def _get_current_native_photo_album(project):
        if not project:
            return None
        if hasattr(project, "GetCurrentPhotoAlbum"):
            try:
                alb = project.GetCurrentPhotoAlbum()
                if alb:
                    return alb
            except Exception:
                pass
        return None

    @staticmethod
    def _list_native_photo_albums(project):
        albums = []
        if not project:
            return albums
        if hasattr(project, "GetPhotoAlbumList"):
            try:
                res = project.GetPhotoAlbumList() or []
                if res:
                    return list(res)
            except Exception:
                pass
        if hasattr(project, "GetPhotoAlbumCount") and hasattr(project, "GetPhotoAlbumByIndex"):
            try:
                cnt = int(project.GetPhotoAlbumCount() or 0)
                for idx in range(1, cnt + 1):
                    alb = project.GetPhotoAlbumByIndex(idx)
                    if alb:
                        albums.append(alb)
            except Exception:
                pass
        return albums

    def _find_native_photo_album_by_name(self, project, target_name):
        for alb in self._list_native_photo_albums(project):
            try:
                if hasattr(alb, "GetName") and alb.GetName() == target_name:
                    return alb
            except Exception:
                pass
        return None

    @staticmethod
    def _get_native_album_items(photo_album):
        if not photo_album:
            return []
        for fn_name in ("GetPhotoList", "GetPhotos", "GetItemList", "GetClipList"):
            if hasattr(photo_album, fn_name):
                try:
                    items = getattr(photo_album, fn_name)()
                    if isinstance(items, (list, tuple)):
                        return list(items)
                    if isinstance(items, dict):
                        return list(items.values())
                except Exception:
                    pass
        return []

    @staticmethod
    def _get_active_item_from_native_album(photo_album):
        if not photo_album:
            return None
        for fn_name in ("GetCurrentPhotoItem", "GetCurrentItem", "GetCurrentVideoItem"):
            if hasattr(photo_album, fn_name):
                try:
                    item = getattr(photo_album, fn_name)()
                    if item:
                        return item
                except Exception:
                    pass
        if hasattr(photo_album, "GetSelectedPhotos"):
            try:
                sel = photo_album.GetSelectedPhotos() or []
                if sel:
                    return sel[0]
            except Exception:
                pass
        items = ResolveBridge._get_native_album_items(photo_album)
        return items[0] if items else None

    def _is_photo_album_container(self, container, native_photo_album=None, project=None):
        """
        Detect whether `container` is a genuine DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`)
        as opposed to a `Timeline` (`Sm2Timeline`).
        In Resolve 21.0.4+, `GetCurrentTimeline()` wraps the active Photo Album's `Sm2Sequence`,
        while `GetTimelineByIndex(1..N)` ONLY lists `Sm2Timeline` objects!
        """
        if not container:
            return False
        if native_photo_album is not None and container == native_photo_album:
            return True
        if not hasattr(container, "GetTrackCount"):
            return True
        name = ""
        try:
            name = (container.GetName() or "").strip()
        except Exception:
            name = ""
        if not name:
            return False
        if project is not None:
            tl_names = self._get_all_sm2timeline_names(project)
            if name not in tl_names:
                return True
            alb_names = set(self.list_existing_photo_album_names(project))
            return name in alb_names
        return name in self._known_albums

    def list_existing_photo_album_names(self, project):
        """
        Return sorted list of genuine DaVinci Resolve `Photo Album` names in the project
        (strictly excludes `Timeline` objects!).
        """
        names = []
        seen = set()
        if not project:
            return names
        for alb in self._list_native_photo_albums(project):
            try:
                nm = (alb.GetName() or "").strip()
                if nm and nm not in seen:
                    seen.add(nm)
                    names.append(nm)
            except Exception:
                pass

        tl_names = self._get_all_sm2timeline_names(project)
        mp = project.GetMediaPool() if hasattr(project, "GetMediaPool") else None
        folders_to_scan = []
        if mp:
            try:
                cur_f = mp.GetCurrentFolder()
                if cur_f:
                    folders_to_scan.append(cur_f)
            except Exception:
                pass
            try:
                root_f = mp.GetRootFolder()
                if root_f and root_f not in folders_to_scan:
                    folders_to_scan.append(root_f)
                for sub_f in ((root_f.GetSubFolderList() or []) if root_f else []):
                    if sub_f and sub_f not in folders_to_scan:
                        folders_to_scan.append(sub_f)
            except Exception:
                pass

        for fld in folders_to_scan:
            try:
                clip_list = fld.GetClipList() or []
            except Exception:
                clip_list = []
            for it in clip_list:
                if self.is_photo_album_mp_item(it, project=project, known_timeline_names=tl_names):
                    try:
                        nm = (it.GetName() or "").strip()
                        if nm and nm not in seen:
                            seen.add(nm)
                            names.append(nm)
                    except Exception:
                        pass
        return names

    def suggest_next_photo_album_name(self, project):
        existing = set(self.list_existing_photo_album_names(project))
        idx = 1
        while f"Photo Album {idx}" in existing:
            idx += 1
        return f"Photo Album {idx}"

    def get_project_timeline_clip(self):
        """
        Returns (project, active_container, active_clip_or_photo_item).
        Supports both Video Timelines / Photo Album Strips AND Resolve 21.1+ native PhotoAlbums!
        """
        if not self.resolve:
            return None, None, None
        pm = self.resolve.GetProjectManager()
        if not pm:
            return None, None, None
        project = pm.GetCurrentProject()
        if not project:
            return None, None, None

        page = None
        try:
            page = self.resolve.GetCurrentPage()
        except Exception:
            pass

        native_album = self._get_current_native_photo_album(project)
        if page == "photo" and native_album:
            p_item = self._get_active_item_from_native_album(native_album)
            if p_item and hasattr(p_item, "GetNodeGraph"):
                return project, native_album, p_item

        timeline = project.GetCurrentTimeline()
        clip = None
        if timeline:
            try:
                clip = timeline.GetCurrentVideoItem()
            except Exception:
                clip = None
            if clip is None and hasattr(timeline, "GetSelectedClips"):
                try:
                    sel = timeline.GetSelectedClips() or []
                    if sel:
                        clip = sel[0]
                except Exception:
                    pass
            if clip is None and hasattr(timeline, "GetItemListInTrack"):
                try:
                    track_items = timeline.GetItemListInTrack("video", 1) or []
                    if track_items:
                        clip = track_items[0]
                except Exception:
                    pass
        if clip is not None:
            return project, timeline, clip

        if native_album:
            p_item = self._get_active_item_from_native_album(native_album)
            if p_item:
                return project, native_album, p_item

        return project, timeline, None

    def inspect_media_context(self):
        """Inspects active Timeline, Photo Album, and selected/imported Media Pool items."""
        ctx = {
            "page": None,
            "mode": "NO_MEDIA",  # TIMELINE | PHOTO_ALBUM_SYNCED | PHOTO_ALBUM_PENDING | NO_MEDIA
            "project": None,
            "timeline": None,
            "photo_album": None,
            "active_container": None,
            "active_album_name": "",
            "suggested_album_name": "Photo Album 1",
            "existing_album_names": [],
            "has_native_album_api": False,
            "clip": None,
            "clip_name": "Belum ada foto / klip aktif",
            "clip_uid": "no_clip",
            "is_photo_clip": False,
            "node_count": 0,
            "album_folder_name": "",
            "album_photo_items": [],
            "folder_video_items": [],
            "album_all_gradeable": [],
            "selected_mp_items": [],
            "selected_photo_items": [],
            "selected_video_items": [],
            "pending_new_photos": 0,
        }
        if not self.resolve:
            return ctx

        try:
            ctx["page"] = self.resolve.GetCurrentPage()
        except Exception:
            ctx["page"] = None

        project, container, clip = self.get_project_timeline_clip()
        ctx["project"] = project
        if not project:
            return ctx

        ctx["timeline"] = project.GetCurrentTimeline()
        ctx["photo_album"] = self._get_current_native_photo_album(project)
        ctx["active_container"] = container
        ctx["clip"] = clip

        mp = project.GetMediaPool()
        ctx["has_native_album_api"] = self._has_native_photo_album_api(project, mp)

        tl_names = self._get_all_sm2timeline_names(project)
        folder = mp.GetCurrentFolder() if mp else None
        if folder:
            try:
                raw_folder_name = folder.GetName() or "Master"
                if raw_folder_name.startswith(self.LEGACY_ALBUM_PREFIX):
                    raw_folder_name = raw_folder_name[len(self.LEGACY_ALBUM_PREFIX):].strip() or "Photo Album 1"
                ctx["album_folder_name"] = raw_folder_name
                raw_items = folder.GetClipList() or []
            except Exception:
                raw_items = []
            photos = [it for it in raw_items if self.is_still_photo_mp_item(it)]
            videos = [it for it in raw_items if self.is_video_mp_item(it)]
            gradeable = [
                it for it in raw_items
                if not self._is_container_mp_item(it, project=project, known_timeline_names=tl_names)
            ]
            ctx["album_photo_items"] = photos
            ctx["folder_video_items"] = videos
            ctx["album_all_gradeable"] = gradeable

        if mp and hasattr(mp, "GetSelectedClips"):
            try:
                sel_mp = [
                    it for it in (mp.GetSelectedClips() or [])
                    if not self._is_container_mp_item(it, project=project, known_timeline_names=tl_names)
                ]
                ctx["selected_mp_items"] = sel_mp
                ctx["selected_photo_items"] = [it for it in sel_mp if self.is_still_photo_mp_item(it)]
                ctx["selected_video_items"] = [it for it in sel_mp if self.is_video_mp_item(it)]
            except Exception:
                pass

        if clip:
            try:
                ctx["clip_name"] = clip.GetName() or "Active Item"
            except Exception:
                ctx["clip_name"] = "Active Item"
            ctx["clip_uid"] = self.get_clip_uid(clip)
            try:
                mpi = clip.GetMediaPoolItem() if hasattr(clip, "GetMediaPoolItem") else clip
                ctx["is_photo_clip"] = self.is_still_photo_mp_item(mpi)
            except Exception:
                ctx["is_photo_clip"] = False
            if hasattr(clip, "GetNodeGraph"):
                try:
                    graph = clip.GetNodeGraph()
                    if graph and hasattr(graph, "GetNumNodes"):
                        ctx["node_count"] = int(graph.GetNumNodes() or 0)
                except Exception:
                    ctx["node_count"] = 0

        container_name = ""
        if container and hasattr(container, "GetName"):
            try:
                container_name = container.GetName() or ""
            except Exception:
                container_name = ""

        is_album_container = self._is_photo_album_container(container, ctx["photo_album"], project=project)
        ctx["existing_album_names"] = self.list_existing_photo_album_names(project)
        ctx["suggested_album_name"] = self.suggest_next_photo_album_name(project)
        if is_album_container and container_name:
            ctx["active_album_name"] = container_name
            ctx["is_photo_clip"] = True

        has_photos_ready = len(ctx["selected_photo_items"]) > 0 or len(ctx["album_photo_items"]) > 0
        on_photo_or_media = ctx["page"] in ("photo", "media")

        if is_album_container and container:
            existing_media_ids = self._get_container_media_ids(container)
            candidate_check = ctx["selected_photo_items"] or ctx["album_photo_items"]
            missing = [
                p for p in candidate_check
                if self._get_mp_media_id(p) not in existing_media_ids
            ]
            ctx["pending_new_photos"] = len(missing)

        if clip and is_album_container:
            ctx["mode"] = "PHOTO_ALBUM_PENDING" if ctx["pending_new_photos"] > 0 else "PHOTO_ALBUM_SYNCED"
        elif on_photo_or_media and (has_photos_ready or len(ctx["selected_mp_items"]) > 0):
            ctx["mode"] = "PHOTO_ALBUM_PENDING"
        elif clip is None and (has_photos_ready or len(ctx["selected_mp_items"]) > 0):
            ctx["mode"] = "PHOTO_ALBUM_PENDING"
        elif clip is not None:
            ctx["mode"] = "TIMELINE"
        else:
            ctx["mode"] = "NO_MEDIA"

        return ctx

    @staticmethod
    def _get_mp_media_id(mp_item):
        if not mp_item:
            return ""
        for attr in ("GetMediaId", "GetUniqueId", "GetName"):
            if hasattr(mp_item, attr):
                try:
                    val = getattr(mp_item, attr)()
                    if val:
                        return str(val)
                except Exception:
                    pass
        return ""

    def _find_timeline_by_name(self, project, target_name):
        if not project or not target_name:
            return None
        try:
            count = int(project.GetTimelineCount() or 0)
        except Exception:
            count = 0
        for idx in range(1, count + 1):
            try:
                tl = project.GetTimelineByIndex(idx)
                if tl and tl.GetName() == target_name:
                    return tl
            except Exception:
                pass
        return None

    def _get_container_media_ids(self, container):
        if not container:
            return set()
        if hasattr(container, "GetTrackCount"):
            return self._get_timeline_media_ids(container)
        ids = set()
        for item in self._get_native_album_items(container):
            try:
                mpi = item.GetMediaPoolItem() if hasattr(item, "GetMediaPoolItem") else item
                mid = self._get_mp_media_id(mpi)
                if mid:
                    ids.add(mid)
            except Exception:
                pass
        return ids

    def _get_timeline_media_ids(self, timeline):
        ids = set()
        if not timeline:
            return ids
        try:
            v_tracks = int(timeline.GetTrackCount("video") or 0)
        except Exception:
            v_tracks = 0
        for t_idx in range(1, v_tracks + 1):
            for item in (timeline.GetItemListInTrack("video", t_idx) or []):
                try:
                    mpi = item.GetMediaPoolItem()
                    mid = self._get_mp_media_id(mpi)
                    if mid:
                        ids.add(mid)
                except Exception:
                    pass
        return ids

    def _iter_container_gradeable_items(self, container, scope="All", src_uid=None, src_cam=None):
        """Iterate gradeable items across either a Timeline OR a Resolve 21 native PhotoAlbum."""
        if not container:
            return []
        targets = []
        if hasattr(container, "GetTrackCount"):
            v_tracks = int(container.GetTrackCount("video") or 0)
            for t_idx in range(1, v_tracks + 1):
                if scope in ("Track 1 Only", "Track 1 Saja") and t_idx != 1:
                    continue
                for c in (container.GetItemListInTrack("video", t_idx) or []):
                    if src_uid and self.get_clip_uid(c) == src_uid:
                        continue
                    if scope in ("Same Camera Metadata", "Kamera Sama"):
                        if not src_cam or self.detect_clip_camera_hint(c) != src_cam:
                            continue
                    elif scope in ("Flagged Clips Only", "Klip Ber-Flag"):
                        try:
                            if not (c.GetFlagList() or []):
                                continue
                        except Exception:
                            continue
                    targets.append(c)
        else:
            for c in self._get_native_album_items(container):
                if src_uid and self.get_clip_uid(c) == src_uid:
                    continue
                if scope in ("Same Camera Metadata", "Kamera Sama"):
                    if not src_cam or self.detect_clip_camera_hint(c) != src_cam:
                        continue
                elif scope in ("Flagged Clips Only", "Klip Ber-Flag"):
                    try:
                        if hasattr(c, "GetFlagList") and not (c.GetFlagList() or []):
                            continue
                    except Exception:
                        continue
                targets.append(c)
        return targets

    @staticmethod
    def _frames_to_timecode(frame_num, fps_float):
        fps = max(1, int(round(fps_float)))
        total = max(0, int(frame_num))
        ff = total % fps
        total_sec = total // fps
        ss = total_sec % 60
        mm = (total_sec // 60) % 60
        hh = total_sec // 3600
        return f"{hh:02d}:{mm:02d}:{ss:02d}:{ff:02d}"

    # --------------------------------------------------------------------------
    # Selection-First Photo Album & Video Timeline Engine (ZERO Folder Generation!)
    # --------------------------------------------------------------------------
    def _try_create_or_update_native_photo_album(self, project, mp, album_name, photo_items):
        """
        Try creating or updating a native Resolve 21.1+ PhotoAlbum object if exposed.
        Never creates any Media Pool folder!
        """
        if not self._has_native_photo_album_api(project, mp):
            return None, 0, False

        alb = self._find_native_photo_album_by_name(project, album_name)
        created_new = False
        added_count = 0

        if alb is None:
            for host, fn_name, args in (
                (mp, "CreatePhotoAlbumFromClips", (album_name, photo_items)),
                (mp, "CreatePhotoAlbum", (album_name, photo_items)),
                (project, "CreatePhotoAlbum", (album_name, photo_items)),
                (mp, "CreateEmptyPhotoAlbum", (album_name,)),
                (mp, "CreatePhotoAlbum", (album_name,)),
                (project, "CreatePhotoAlbum", (album_name,)),
            ):
                if host is not None and hasattr(host, fn_name):
                    try:
                        alb = getattr(host, fn_name)(*args)
                        if alb:
                            created_new = True
                            if len(args) == 2:
                                added_count = len(photo_items)
                            break
                    except Exception:
                        continue

        if alb is None:
            return None, 0, False

        if hasattr(project, "SetCurrentPhotoAlbum"):
            try:
                project.SetCurrentPhotoAlbum(alb)
            except Exception:
                pass

        existing_ids = self._get_container_media_ids(alb)
        missing = [it for it in photo_items if self._get_mp_media_id(it) not in existing_ids]
        if missing:
            appended = False
            for host, fn_name in (
                (alb, "AddPhotos"),
                (alb, "AppendPhotos"),
                (mp, "AppendToPhotoAlbum"),
            ):
                if host is not None and hasattr(host, fn_name):
                    try:
                        if getattr(host, fn_name)(missing):
                            added_count += len(missing)
                            appended = True
                            break
                    except Exception:
                        continue
            if not appended and created_new and added_count == 0:
                added_count = len(existing_ids)

        return alb, added_count, created_new

    def create_photo_album_from_imported(
        self,
        album_name="",
        add_to_existing=False,
        require_selection=False,
        switch_page=True,
    ):
        """
        Create a genuine DaVinci Resolve `Photo Album` (`Sm2MpPhotoAlbumClip`, stacked-photos icon —
        NEVER a `Timeline`!) or append selected imported photos to an existing Photo Album:
          1. User imports photos into Media Pool
          2. User selects photos in Media Pool (falls back to imported photos in current bin if none highlighted)
          3. User inputs Photo Album name
          4. Creates genuine Photo Album (or adds selected photos via `Add Photo(s) to Album`) with ZERO folders & ZERO timelines!
        """
        ctx = self.inspect_media_context()
        project = ctx["project"]
        mp = project.GetMediaPool() if project else None
        if not project or not mp:
            return False, "Project atau Media Pool DaVinci Resolve tidak ditemukan.", None

        # Step 1: Selection-first photo lookup
        used_selection = False
        if ctx["selected_photo_items"]:
            photo_candidates = list(ctx["selected_photo_items"])
            used_selection = True
        elif ctx["selected_mp_items"] and not any(self.is_video_mp_item(x) for x in ctx["selected_mp_items"]):
            photo_candidates = list(ctx["selected_mp_items"])
            used_selection = True
        elif not require_selection and ctx["album_photo_items"]:
            photo_candidates = list(ctx["album_photo_items"])
            used_selection = False
        else:
            return (
                False,
                "Import beberapa foto ke Media Pool lalu pilih (select) foto yang ingin dibuatkan Photo Album.",
                None,
            )

        # Step 2: Resolve exact Photo Album name
        existing_albums = set(ctx.get("existing_album_names") or [])
        clean_name = str(album_name or "").strip()
        if not clean_name:
            if add_to_existing and ctx["active_album_name"] in existing_albums:
                clean_name = ctx["active_album_name"]
            else:
                clean_name = ctx["suggested_album_name"] or "Photo Album 1"

        is_existing_target = bool(add_to_existing and clean_name in existing_albums)

        # If targeting an existing Photo Album that is ALREADY the active sequence and already contains all candidate photos,
        # skip context-menu automation and simply switch to grading page so the user can grade immediately!
        if is_existing_target and ctx["timeline"]:
            try:
                cur_seq_name = (ctx["timeline"].GetName() or "").strip()
            except Exception:
                cur_seq_name = ""
            if cur_seq_name == clean_name:
                existing_ids = self._get_timeline_media_ids(ctx["timeline"])
                new_only = [it for it in photo_candidates if self._get_mp_media_id(it) not in existing_ids]
                if not new_only:
                    if switch_page:
                        target_page = "color" if ctx["page"] == "color" else "photo"
                        try:
                            if self.resolve.GetCurrentPage() != target_page:
                                self.resolve.OpenPage(target_page)
                        except Exception:
                            pass
                    _, _, active_clip = self.get_project_timeline_clip()
                    return True, f"Photo Album '{clean_name}' siap digrading.", active_clip
                photo_candidates = new_only
                used_selection = False

        # Guard: prevent name collision with an existing Video Timeline of the same name
        tl_names = self._get_all_sm2timeline_names(project)
        if clean_name in tl_names and not is_existing_target:
            return (
                False,
                f"Nama '{clean_name}' sudah dipakai oleh Video Timeline. Gunakan nama lain untuk Photo Album.",
                None,
            )

        self._register_known_album_name(clean_name)

        # Step 3A: Try Resolve 21.1.2+ native Python PhotoAlbum API if exposed
        native_alb, nat_added, nat_created = self._try_create_or_update_native_photo_album(
            project, mp, clean_name, photo_candidates
        )
        if native_alb is not None:
            if switch_page and ctx["page"] not in ("photo", "color"):
                try:
                    self.resolve.OpenPage("photo")
                except Exception:
                    pass
            _, _, active_clip = self.get_project_timeline_clip()
            sel_count = len(photo_candidates)
            if nat_created:
                return True, f"Photo Album '{clean_name}' dibuat ({sel_count} foto).", active_clip
            if nat_added > 0:
                return True, f"+{nat_added} foto ditambahkan ke Photo Album '{clean_name}'.", active_clip
            return True, f"Photo Album '{clean_name}' aktif.", active_clip

        # Step 3B: Drive DaVinci Resolve 21's native Photo Album UI (`Create New Photo Album Using Selected Clips...`
        #          / `Add Photo(s) to Album`) -> creates genuine `Sm2MpPhotoAlbumClip` (NEVER a Timeline!)
        try:
            if platform.system() == "Windows":
                ok_uia, msg_uia = create_or_append_photo_album_win_uia(
                    self.resolve,
                    project,
                    mp,
                    album_name=clean_name,
                    photo_items=photo_candidates,
                    is_existing_album=is_existing_target,
                    user_had_selection=used_selection,
                    album_checker_fn=lambda it: self.is_photo_album_mp_item(it, project=project, known_timeline_names=tl_names),
                )
            elif platform.system() == "Darwin":
                ok_uia, msg_uia = create_photo_album_macos_applescript(clean_name)
            else:
                ok_uia, msg_uia = False, "Pembuatan Photo Album otomatis belum didukung di sistem operasi ini."
        except Exception as exc:  # never let automation errors crash the CutFlow UI loop
            ok_uia, msg_uia = False, f"Automasi Photo Album gagal: {exc}"

        if not ok_uia:
            return False, msg_uia, None

        if switch_page:
            target_page = "color" if ctx["page"] == "color" else "photo"
            try:
                if self.resolve.GetCurrentPage() != target_page:
                    self.resolve.OpenPage(target_page)
            except Exception:
                pass

        _, container, active_clip = self.get_project_timeline_clip()
        container_name = ""
        try:
            container_name = (container.GetName() or "").strip() if container else ""
        except Exception:
            container_name = ""
        if (active_clip is None or container_name != clean_name) and platform.system() == "Windows":
            # Photo Album exists but is not yet the active sequence -> open it so grading works immediately
            try:
                open_existing_photo_album_win_uia(self.resolve, project, mp, clean_name)
            except Exception:
                pass
            _, _, active_clip = self.get_project_timeline_clip()

        return True, msg_uia, active_clip

    def activate_existing_photo_album(self, album_name="", switch_page=True):
        """Open/activate an existing Photo Album in Media Pool (e.g. when user created one manually and clicked 'Muat')."""
        ctx = self.inspect_media_context()
        project = ctx["project"]
        mp = project.GetMediaPool() if project else None
        if not project or not mp:
            return False
        existing = list(ctx.get("existing_album_names") or [])
        target_name = str(album_name or "").strip() or (existing[-1] if existing else "")
        if not target_name:
            return False
        if platform.system() == "Windows":
            try:
                open_existing_photo_album_win_uia(self.resolve, project, mp, target_name)
            except Exception:
                pass
        if switch_page and ctx.get("page") not in ("photo", "color"):
            try:
                self.resolve.OpenPage("photo")
            except Exception:
                pass
        _, _, clip = self.get_project_timeline_clip()
        return clip is not None

    def create_or_sync_video_timeline(self, timeline_name="", switch_page=True):
        """Create or append selected/imported video clips to a Video Timeline (no folder created)."""
        ctx = self.inspect_media_context()
        project = ctx["project"]
        mp = project.GetMediaPool() if project else None
        if not project or not mp:
            return False, "Project atau Media Pool DaVinci Resolve tidak ditemukan.", None

        candidates = (
            ctx["selected_video_items"]
            or ctx["selected_mp_items"]
            or ctx["folder_video_items"]
            or ctx["album_all_gradeable"]
        )
        if not candidates:
            if ctx["timeline"] and ctx["clip"]:
                if switch_page and ctx["page"] != "color":
                    try:
                        self.resolve.OpenPage("color")
                    except Exception:
                        pass
                return True, f"Timeline '{ctx['timeline'].GetName()}' aktif pada klip '{ctx['clip_name']}'.", ctx["clip"]
            return False, "Import lalu pilih klip video di Media Pool terlebih dahulu.", None

        clean_tl_name = str(timeline_name or "").strip()
        if not clean_tl_name:
            if ctx["timeline"] and not self._is_photo_album_container(ctx["timeline"], ctx["photo_album"], project=project):
                try:
                    clean_tl_name = ctx["timeline"].GetName() or ""
                except Exception:
                    clean_tl_name = ""
            if not clean_tl_name:
                base_folder = ctx["album_folder_name"] or "1"
                clean_tl_name = "Timeline 1" if base_folder == "Master" else f"Timeline {base_folder}"

        tl = self._find_timeline_by_name(project, clean_tl_name)
        created_new = False
        added_count = 0

        if tl is None:
            tl = mp.CreateTimelineFromClips(clean_tl_name, candidates)
            if tl is None:
                tl = mp.CreateEmptyTimeline(clean_tl_name)
                if tl:
                    project.SetCurrentTimeline(tl)
                    mp.AppendToTimeline(candidates)
            if tl is None:
                return False, f"Gagal membuat Video Timeline '{clean_tl_name}'.", None
            created_new = True
            added_count = len(candidates)
        else:
            project.SetCurrentTimeline(tl)
            existing_ids = self._get_timeline_media_ids(tl)
            new_clips = [it for it in candidates if self._get_mp_media_id(it) not in existing_ids]
            if new_clips:
                mp.AppendToTimeline(new_clips)
                added_count = len(new_clips)

        project.SetCurrentTimeline(tl)
        if ctx["selected_mp_items"]:
            sel_mid = self._get_mp_media_id(ctx["selected_mp_items"][0])
            self._jump_timeline_to_media_id(project, tl, sel_mid)

        if switch_page and ctx["page"] != "color":
            try:
                self.resolve.OpenPage("color")
            except Exception:
                pass

        _, _, active_clip = self.get_project_timeline_clip()
        total_clips = len(self._get_timeline_media_ids(tl))

        if created_new:
            msg = f"Video Timeline '{clean_tl_name}' dibuat ({added_count} klip)."
        elif added_count > 0:
            msg = f"+{added_count} klip ditambahkan ke Timeline '{clean_tl_name}' (total {total_clips} klip)."
        else:
            msg = f"Video Timeline '{clean_tl_name}' aktif ({total_clips} klip)."

        return True, msg, active_clip

    def sync_media_target(self, target_mode="photo_album", custom_name="", add_to_existing=False, switch_page=True):
        """
        Unified Media Target Dispatcher:
        - 'photo_album'    : Creates Photo Album or adds selected photos to Photo Album (no folder created)
        - 'video_timeline' : Creates or appends selected video clips to Video Timeline
        """
        mode = str(target_mode or "photo_album").lower()
        if mode == "video_timeline":
            return self.create_or_sync_video_timeline(timeline_name=custom_name, switch_page=switch_page)
        return self.create_photo_album_from_imported(
            album_name=custom_name,
            add_to_existing=add_to_existing,
            require_selection=False,
            switch_page=switch_page,
        )

    def sync_active_photo_album(self, switch_to_color_page=True):
        """Backward-compatible alias calling create_photo_album_from_imported()."""
        return self.create_photo_album_from_imported(switch_page=switch_to_color_page)

    def _jump_timeline_to_media_id(self, project, timeline, target_media_id):
        if not timeline or not target_media_id:
            return
        try:
            fps_str = str(timeline.GetSetting("timelineFrameRate") or project.GetSetting("timelineFrameRate") or "24")
            fps_val = float(fps_str.split()[0])
        except Exception:
            fps_val = 24.0

        for item in (timeline.GetItemListInTrack("video", 1) or []):
            try:
                mid = self._get_mp_media_id(item.GetMediaPoolItem())
                if mid == target_media_id:
                    start_frame = int(item.GetStart())
                    tc = self._frames_to_timecode(start_frame, fps_val)
                    timeline.SetCurrentTimecode(tc)
                    return
            except Exception:
                pass

    # --------------------------------------------------------------------------
    # Clip Identifiers & Auto Camera Profile Hint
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
        if not clip:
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
        """Suggest the best beginner-friendly Camera Profile label based on clip metadata or photo type."""
        hint = self.detect_clip_camera_hint(clip)
        if hint:
            matched = resolve_camera_label(hint)
            if matched != "Standar / Non-LOG (Rec.709)":
                return matched
        try:
            mpi = clip.GetMediaPoolItem() if (clip and hasattr(clip, "GetMediaPoolItem")) else clip
            if self.is_still_photo_mp_item(mpi):
                return "Foto Kamera / HP (sRGB)"
        except Exception:
            pass
        return "Standar / Non-LOG (Rec.709)"

    # --------------------------------------------------------------------------
    # Per-Clip State Storage
    # --------------------------------------------------------------------------
    def _cache_file_for_clip(self, clip):
        uid = sanitize_filename(self.get_clip_uid(clip), 64)
        return os.path.join(STATE_CACHE_DIR, f"{uid}.json")

    def load_clip_state(self, clip):
        state = make_default_clip_state()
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
                if mpi:
                    raw = mpi.GetMetadata(METADATA_STATE_KEY)
                    if raw:
                        loaded = json.loads(raw)
            except Exception:
                loaded = None

        if isinstance(loaded, dict):
            for k in state.keys():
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
        else:
            # Smart initial defaults for a brand-new ungraded photo or clip
            rec_cam = self.detect_recommended_camera_profile(clip)
            state["camera_profile"] = rec_cam
            if rec_cam == "Foto Kamera / HP (sRGB)":
                state["template_id"] = "photo_album_srgb"

        live_lut = self.read_node_lut(clip, NODE_LUT)
        if live_lut:
            state["lut_rel_path"] = live_lut
            if self.lut_catalog:
                matched = self.lut_catalog.find_by_resolve_lut_value(live_lut)
                if matched:
                    state["lut_category"] = matched["category"]

        # Detect if the clip already has CutFlow's 12 labeled nodes + OFX CST applied
        if not state.get("cst_ofx_ready") and hasattr(clip, "GetNodeGraph"):
            try:
                graph = clip.GetNodeGraph()
                if graph and self._graph_has_cutflow_cst_nodes(graph):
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
            if mpi:
                mpi.SetMetadata(METADATA_STATE_KEY, payload)
        except Exception:
            pass

    # --------------------------------------------------------------------------
    # Native 12-Node .drx Builder + Real OFX CST In/Out + Node Labels
    # --------------------------------------------------------------------------
    def ensure_default_master_drx_files(self):
        """Ensure the 3 default Master .drx files exist on disk with labels & OFX CST."""
        generated = []
        for tmpl_label, tmpl_info in MASTER_TEMPLATES.items():
            cam_default = (
                "Foto Kamera / HP (sRGB)"
                if tmpl_info["id"] == "photo_album_srgb"
                else "Standar / Non-LOG (Rec.709)"
            )
            dst = os.path.join(MASTER_TEMPLATES_DIR, tmpl_info["file"])
            try:
                build_cutflow_12node_drx(dst, template_label=tmpl_label, camera_label=cam_default)
                generated.append(dst)
            except Exception:
                pass
        return generated

    def get_available_drx_templates(self):
        if not os.path.isdir(MASTER_TEMPLATES_DIR):
            return []
        return sorted(f for f in os.listdir(MASTER_TEMPLATES_DIR) if f.lower().endswith(".drx"))

    def build_dynamic_drx_for_profile(self, template_label, camera_label, state=None):
        """
        Generate a tailored 12-node .drx file configured with the exact ResolveFX
        Color Space Transform (CST IN on Node 01 + CST OUT on Node 11) and all 12 Node Labels!
        """
        tmpl_info = resolve_template_info(template_label)
        cam_canon = resolve_camera_label(camera_label)
        cam_slug = sanitize_filename(cam_canon, 32)
        fname = f"CutFlow_{tmpl_info['id']}__{cam_slug}.drx"

        for target_dir in (MASTER_TEMPLATES_DIR, TEMP_DIR, tempfile.gettempdir()):
            try:
                out_path = os.path.join(target_dir, fname)
                build_cutflow_12node_drx(
                    out_path,
                    template_label=template_label,
                    camera_label=cam_canon,
                    state=state,
                )
                if os.path.isfile(out_path):
                    return out_path
            except Exception:
                continue
        return os.path.join(MASTER_TEMPLATES_DIR, tmpl_info["file"])

    @staticmethod
    def apply_node_labels(clip):
        """
        Apply all 12 Node Labels via Graph.SetNodeLabel when supported (Resolve 21.1.2+),
        complementing the F6 protobuf node labels embedded inside the .drx for Resolve 21.0.x.
        """
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph or not hasattr(graph, "SetNodeLabel"):
            return False
        num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else TOTAL_PIPELINE_NODES
        applied = False
        for idx, lbl in NODE_LABELS.items():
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
        auto_sync_album=True,
        sync_target_mode="photo_album",
        album_name="",
        apply_template_fx_defaults=True,
    ):
        """
        1-Click 12-Node Setup:
        - Builds and applies native 12-node .drx with real ResolveFX CST IN (Node 01),
          CST OUT (Node 11), NR (Node 02), Halation (Node 07), Glow (Node 08), and all 12 Node Labels!
        - Preserves and re-applies the user's current sliders & LUT non-destructively!
        """
        ctx = self.inspect_media_context()
        project = ctx["project"]
        clip = ctx["clip"]

        if not project:
            return False, "ERROR", "Tidak ada project DaVinci Resolve yang aktif."

        if clip is None and auto_sync_album:
            if ctx["selected_photo_items"] or ctx["album_photo_items"] or ctx["selected_mp_items"] or ctx["folder_video_items"]:
                ok_s, _, synced_clip = self.sync_media_target(
                    sync_target_mode,
                    custom_name=album_name,
                    switch_page=True,
                )
                if ok_s and synced_clip:
                    _, _, clip = self.get_project_timeline_clip()

        if not clip:
            return (
                False,
                "ERROR",
                "Belum ada foto/klip aktif. Buat/buka Photo Album atau Timeline terlebih dahulu.",
            )

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            try:
                self.resolve.OpenPage("color")
                graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
            except Exception:
                graph = None
        if not graph:
            return False, "ERROR", "NodeGraph belum terbaca. Buka foto/klip di Color Page."

        tmpl_canon = resolve_template_label(template_label)
        cam_canon = resolve_camera_label(camera_label)
        tmpl_info = resolve_template_info(tmpl_canon)

        state["template_id"] = tmpl_info["id"]
        state["camera_profile"] = cam_canon
        if apply_template_fx_defaults:
            for k, val in tmpl_info["fx_defaults"].items():
                state[k] = val

        drx_path = self.build_dynamic_drx_for_profile(tmpl_canon, cam_canon, state=state)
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
                f"Gagal menerapkan struktur 12-Node ({os.path.basename(drx_path)}) ke klip aktif.",
            )

        state["cst_ofx_ready"] = True
        self.apply_node_labels(clip)
        self.apply_all_unlocked_nodes(
            clip,
            state,
            template_label=tmpl_canon,
            camera_label=cam_canon,
            project=project,
        )
        self.save_clip_state(clip, state)

        clip_title = "Klip"
        try:
            clip_title = clip.GetName() or "Klip"
        except Exception:
            pass

        return (
            True,
            "SUCCESS",
            f"12-Node berlabel + CST ({cam_canon} -> {tmpl_canon}) aktif pada '{clip_title}'.",
        )

    # --------------------------------------------------------------------------
    # Complete 12-Node Drivers (N01 .. N12)
    # --------------------------------------------------------------------------
    @staticmethod
    def _node_has_ofx_or_dctl(graph, node_idx):
        if not graph or not hasattr(graph, "GetToolsInNode"):
            return False
        try:
            tools = graph.GetToolsInNode(node_idx) or []
            for t in tools:
                tl = str(t).lower()
                if any(k in tl for k in ("transform", "cst", "dctl", "halation", "glow", "noise", "ofx", "resolvefx")):
                    return True
        except Exception:
            pass
        return False

    @classmethod
    def _graph_has_cutflow_cst_nodes(cls, graph):
        if not graph:
            return False
        try:
            num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
            if num < TOTAL_PIPELINE_NODES:
                return False
            if cls._node_has_ofx_or_dctl(graph, NODE_CST_IN) and cls._node_has_ofx_or_dctl(graph, NODE_CST_OUT):
                return True
            if hasattr(graph, "GetNodeLabel"):
                lbl1 = str(graph.GetNodeLabel(NODE_CST_IN) or "").strip().upper()
                lbl11 = str(graph.GetNodeLabel(NODE_CST_OUT) or "").strip().upper()
                if "CST" in lbl1 and "CST" in lbl11:
                    return True
        except Exception:
            pass
        return False

    def _set_graph_lut(self, clip, node_idx, lut_path_or_rel):
        if not clip or not hasattr(clip, "GetNodeGraph"):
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

    def read_node_lut(self, clip, node_idx=NODE_LUT):
        if not clip:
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
        """
        Ensure Node 01 (CST IN) and Node 11 (CST OUT) are active.
        When real ResolveFX Color Space Transform is installed via CutFlow's native .drx
        (`cst_ofx_ready=True`), never attach a `.cube` LUT on Node 01/11 (prevents double CST!).
        """
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < NODE_CST_OUT:
            return

        has_native_ofx_cst = (
            bool(state and state.get("cst_ofx_ready"))
            or self._graph_has_cutflow_cst_nodes(graph)
        )
        if has_native_ofx_cst:
            for idx in (NODE_CST_IN, NODE_CST_OUT):
                try:
                    graph.SetNodeEnabled(idx, True)
                except Exception:
                    pass
                if self.read_node_lut(clip, idx):
                    self._set_graph_lut(clip, idx, "")
            return

        # Fallback only for legacy non-DRX manual node graphs lacking OFX CST
        self.ensure_system_luts_ready(project)
        cam_cfg = resolve_camera_info(camera_label)
        tmpl_cfg = resolve_template_info(template_label)

        in_lut_name = cam_cfg.get("in_lut", "")
        out_lut_name = tmpl_cfg.get("out_lut", "CST_Out_DWG_to_Rec709.cube")

        if not self._node_has_ofx_or_dctl(graph, NODE_CST_IN):
            if in_lut_name:
                in_abs = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, in_lut_name)
                self._set_graph_lut(clip, NODE_CST_IN, in_abs)
                graph.SetNodeEnabled(NODE_CST_IN, True)
            else:
                self._set_graph_lut(clip, NODE_CST_IN, "")

        if not self._node_has_ofx_or_dctl(graph, NODE_CST_OUT):
            if in_lut_name and out_lut_name:
                out_abs = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, out_lut_name)
                self._set_graph_lut(clip, NODE_CST_OUT, out_abs)
                graph.SetNodeEnabled(NODE_CST_OUT, True)
            elif not in_lut_name:
                self._set_graph_lut(clip, NODE_CST_OUT, "")

    def apply_node03_wb(self, clip, state):
        if not clip or state.get("lock_wb") or not hasattr(clip, "SetCDL"):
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
            "NodeIndex": str(NODE_WB),
            "Slope": f"{r_s:.5f} {g_s:.5f} {b_s:.5f}",
            "Offset": "0.00000 0.00000 0.00000",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": "1.00000",
        }))

    def apply_node04_exposure(self, clip, state):
        if not clip or state.get("lock_exp") or not hasattr(clip, "SetCDL"):
            return False
        ev = float(state.get("exposure", 0.0))
        off = float(state.get("offset", 0.0))
        gain = max(0.02, math.pow(2.0, ev * 0.38))

        return bool(clip.SetCDL({
            "NodeIndex": str(NODE_EXPOSURE),
            "Slope": f"{gain:.5f} {gain:.5f} {gain:.5f}",
            "Offset": f"{off:.5f} {off:.5f} {off:.5f}",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": "1.00000",
        }))

    def apply_node05_contrast(self, clip, state):
        if not clip or state.get("lock_con") or not hasattr(clip, "SetCDL"):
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
            "NodeIndex": str(NODE_CONTRAST),
            "Slope": f"{slope:.5f} {slope:.5f} {slope:.5f}",
            "Offset": f"{offset:.5f} {offset:.5f} {offset:.5f}",
            "Power": f"{pwr:.5f} {pwr:.5f} {pwr:.5f}",
            "Saturation": "1.00000",
        }))

    def apply_node06_saturation(self, clip, state):
        if not clip or state.get("lock_sat") or not hasattr(clip, "SetCDL"):
            return False
        sat_ui = max(0.0, min(100.0, float(state.get("saturation", 50.00))))
        cdl_sat = sat_ui / 50.0

        return bool(clip.SetCDL({
            "NodeIndex": str(NODE_SATURATION),
            "Slope": "1.00000 1.00000 1.00000",
            "Offset": "0.00000 0.00000 0.00000",
            "Power": "1.00000 1.00000 1.00000",
            "Saturation": f"{cdl_sat:.5f}",
        }))

    def apply_node07_08_postfx_fallbacks(self, clip, state=None, project=None):
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        if (state and state.get("cst_ofx_ready")) or self._graph_has_cutflow_cst_nodes(graph):
            return

        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        self.ensure_system_luts_ready(project)

        if num_nodes >= NODE_HALATION and not self._node_has_ofx_or_dctl(graph, NODE_HALATION):
            hal_lut = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, "FX_07_Halation_WarmShoulder.cube")
            if os.path.exists(hal_lut) and not self.read_node_lut(clip, NODE_HALATION):
                self._set_graph_lut(clip, NODE_HALATION, hal_lut)

        if num_nodes >= NODE_GLOW and not self._node_has_ofx_or_dctl(graph, NODE_GLOW):
            glow_lut = os.path.join(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR, "FX_08_SoftGlow_HighlightLift.cube")
            if os.path.exists(glow_lut) and not self.read_node_lut(clip, NODE_GLOW):
                self._set_graph_lut(clip, NODE_GLOW, glow_lut)

    def apply_node09_hsl(self, clip, state, project=None):
        if not clip or state.get("lock_hsl") or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < NODE_HSL:
            return False

        if is_hsl_neutral(state):
            self._set_graph_lut(clip, NODE_HSL, "")
            return True

        uid = sanitize_filename(self.get_clip_uid(clip), 24)
        dyn_dir = self._writable_dynamic_lut_dir()
        out_cube = os.path.join(dyn_dir, f"N09_HSL_{uid}.cube")
        bake_node09_hsl_lut(out_cube, state, size=17)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        graph.SetNodeEnabled(NODE_HSL, bool(state.get("hsl_on", True)))
        return self._set_graph_lut(clip, NODE_HSL, out_cube)

    def apply_node10_tone_live_cdl(self, clip, state):
        if not clip or state.get("lock_tone") or not hasattr(clip, "SetCDL"):
            return False
        if self.read_node_lut(clip, NODE_TONE):
            self._set_graph_lut(clip, NODE_TONE, "")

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
            "NodeIndex": str(NODE_TONE),
            "Slope": f"{slope:.5f} {slope:.5f} {slope:.5f}",
            "Offset": f"{offset:.5f} {offset:.5f} {offset:.5f}",
            "Power": f"{power:.5f} {power:.5f} {power:.5f}",
            "Saturation": f"{sat:.5f}",
        }))

    def bake_and_apply_node10_precision_lut(self, clip, state, project=None):
        if not clip or state.get("lock_tone") or not hasattr(clip, "GetNodeGraph"):
            return False
        graph = clip.GetNodeGraph()
        if not graph:
            return False
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < NODE_TONE:
            return False

        if hasattr(clip, "SetCDL"):
            clip.SetCDL({
                "NodeIndex": str(NODE_TONE),
                "Slope": "1.00000 1.00000 1.00000",
                "Offset": "0.00000 0.00000 0.00000",
                "Power": "1.00000 1.00000 1.00000",
                "Saturation": "1.00000",
            })

        if is_tone_neutral(state):
            self._set_graph_lut(clip, NODE_TONE, "")
            return True

        uid = sanitize_filename(self.get_clip_uid(clip), 24)
        dyn_dir = self._writable_dynamic_lut_dir()
        out_cube = os.path.join(dyn_dir, f"N10_Tone_{uid}.cube")
        bake_node10_tone_lut(out_cube, state, size=17)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        graph.SetNodeEnabled(NODE_TONE, bool(state.get("tone_on", True)))
        return self._set_graph_lut(clip, NODE_TONE, out_cube)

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

    def apply_node_toggles(self, clip, state):
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 12
        toggle_map = {
            NODE_CST_IN: True,
            NODE_NR: bool(state.get("nr_on", False)),
            NODE_WB: True,
            NODE_EXPOSURE: True,
            NODE_CONTRAST: True,
            NODE_SATURATION: True,
            NODE_HALATION: bool(state.get("halation_on", False)),
            NODE_GLOW: bool(state.get("glow_on", False)),
            NODE_HSL: bool(state.get("hsl_on", True)),
            NODE_TONE: bool(state.get("tone_on", True)),
            NODE_CST_OUT: True,
            NODE_LUT: bool(state.get("lut_on", True)),
        }
        for idx, enabled in toggle_map.items():
            if idx <= num_nodes:
                try:
                    graph.SetNodeEnabled(idx, enabled)
                except Exception:
                    pass

    def set_before_after_bypass(self, clip, state, bypass_grade=False):
        """
        Pocket Grade-style Before / After live toggle:
        - `bypass_grade=True` (BEFORE): Disables grading nodes N02..N10 & N12 while keeping
          N01 (CST IN) and N11 (CST OUT) active so LOG/Camera footage stays properly normalized!
        - `bypass_grade=False` (AFTER): Restores all grading nodes according to `state`.
        """
        if not clip or not hasattr(clip, "GetNodeGraph"):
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

        if num_nodes >= NODE_CST_OUT:
            for idx in range(1, num_nodes + 1):
                keep_on = idx in (NODE_CST_IN, NODE_CST_OUT)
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

    def apply_node12_lut(self, clip, lut_path_or_rel, state=None, project=None):
        if not clip:
            return False
        if state and state.get("lock_lut"):
            return False

        ok = self._set_graph_lut(clip, NODE_LUT, lut_path_or_rel)
        if not ok and project:
            try:
                project.RefreshLUTList()
                self._lut_list_refreshed = True
            except Exception:
                pass
            ok = self._set_graph_lut(clip, NODE_LUT, lut_path_or_rel)

        if ok and state is not None:
            if lut_path_or_rel:
                norm_root = os.path.normcase(os.path.abspath(RESOLVE_LUT_ROOT))
                norm_in = os.path.normcase(os.path.abspath(lut_path_or_rel))
                if os.path.isabs(lut_path_or_rel) and norm_in.startswith(norm_root + os.sep):
                    state["lut_rel_path"] = os.path.relpath(lut_path_or_rel, RESOLVE_LUT_ROOT).replace("\\", "/")
                else:
                    state["lut_rel_path"] = lut_path_or_rel
            else:
                state["lut_rel_path"] = ""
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
        if not state.get("lock_lut"):
            if state.get("lut_rel_path"):
                self.apply_node12_lut(clip, state["lut_rel_path"], state, project=project)

    def inspect_12node_diagnostics(self, clip):
        if not clip:
            return ["(Belum ada foto/klip aktif untuk dicek)"]
        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            return ["(NodeGraph tidak tersedia - buka Color Page)"]
        num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        lines = [f"Jumlah Node Aktif: {num} / {TOTAL_PIPELINE_NODES}"]
        for idx in range(1, min(num, TOTAL_PIPELINE_NODES) + 1):
            live_lbl = ""
            if hasattr(graph, "GetNodeLabel"):
                try:
                    live_lbl = str(graph.GetNodeLabel(idx) or "").strip()
                except Exception:
                    live_lbl = ""
            role = live_lbl or NODE_LABELS.get(idx, f"Node {idx}")
            hint = NODE_PARAM_HINTS.get(idx, "")
            lut = self.read_node_lut(clip, idx)
            lut_note = f" | LUT: {os.path.basename(lut)}" if lut else ""
            lines.append(f"#{idx:02d} [{role}] -> {hint}{lut_note}")
        if num < TOTAL_PIPELINE_NODES:
            lines.append(f"! Klik 'Pasang 12-Node + CST' di Tab 1 untuk melengkapi {TOTAL_PIPELINE_NODES} Node.")
        return lines

    # --------------------------------------------------------------------------
    # True Clean Base Still Capture & CutFlow_xxxxxx.cube Permanent LUT Save
    # --------------------------------------------------------------------------
    def export_clean_source_still(self, project, clip, out_png_path):
        """
        Captures the TRUE ungraded camera-normalized base image by temporarily bypassing
        grading nodes N02..N10 and N12 (leaving ONLY N01 CST IN and N11 CST OUT active!).
        """
        if not project or not clip:
            return False
        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        state = self.load_clip_state(clip)

        restore_states = {
            NODE_NR: bool(state.get("nr_on", False)),
            NODE_WB: True,
            NODE_EXPOSURE: True,
            NODE_CONTRAST: True,
            NODE_SATURATION: True,
            NODE_HALATION: bool(state.get("halation_on", False)),
            NODE_GLOW: bool(state.get("glow_on", False)),
            NODE_HSL: bool(state.get("hsl_on", True)),
            NODE_TONE: bool(state.get("tone_on", True)),
            NODE_LUT: bool(state.get("lut_on", True)),
        }

        num = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0
        if graph and num > 0:
            if num >= NODE_CST_OUT:
                for idx in range(1, num + 1):
                    if idx in (NODE_CST_IN, NODE_CST_OUT):
                        continue
                    try:
                        graph.SetNodeEnabled(idx, False)
                    except Exception:
                        pass
            else:
                for idx in range(1, num + 1):
                    try:
                        graph.SetNodeEnabled(idx, False)
                    except Exception:
                        pass

        if os.path.exists(out_png_path):
            try:
                os.remove(out_png_path)
            except OSError:
                pass

        try:
            project.ExportCurrentFrameAsStill(out_png_path)
        finally:
            if graph and num > 0:
                if num >= NODE_CST_OUT:
                    for idx, was_on in restore_states.items():
                        if idx <= num:
                            try:
                                graph.SetNodeEnabled(idx, was_on)
                            except Exception:
                                pass
                else:
                    for idx in range(1, num + 1):
                        try:
                            graph.SetNodeEnabled(idx, True)
                        except Exception:
                            pass

        return os.path.exists(out_png_path)

    def save_permanent_lut(self, project, src_cube_path, custom_name):
        """
        Save a .cube LUT permanently using the standardized `CutFlow_xxxxxx.cube` template,
        updating its `TITLE "CutFlow_xxxxxx"` header and refreshing Resolve + LutCatalog!
        """
        if not src_cube_path or not os.path.exists(src_cube_path):
            return False, "Pasang LUT atau jalankan Copy Warna Referensi terlebih dahulu."

        cutflow_fname = format_cutflow_lut_filename(custom_name or "Custom")
        cutflow_stem = os.path.splitext(cutflow_fname)[0]

        try:
            with open(src_cube_path, "r", encoding="utf-8", errors="ignore") as f:
                raw_lines = f.readlines()
        except Exception as exc:
            return False, f"Gagal membaca file LUT sumber: {exc}"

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

        return True, f"LUT tersimpan sebagai '{cutflow_fname}' ({target_dir})."

    # --------------------------------------------------------------------------
    # Global 60fps Performance Mode & Selective Sync (Timeline + Photo Album!)
    # --------------------------------------------------------------------------
    def set_global_performance_mode(self, container, enable_heavy_fx):
        if not container:
            return 0
        items = self._iter_container_gradeable_items(container, scope="All")
        touched = 0
        for c in items:
            if not hasattr(c, "GetNodeGraph"):
                continue
            graph = c.GetNodeGraph()
            if not graph:
                continue
            num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 12
            if not enable_heavy_fx:
                for n_idx in HEAVY_FX_NODES:
                    if n_idx <= num:
                        try:
                            graph.SetNodeEnabled(n_idx, False)
                        except Exception:
                            pass
            else:
                st = self.load_clip_state(c)
                for n_idx, key, fallback in (
                    (NODE_NR, "nr_on", False),
                    (NODE_HALATION, "halation_on", False),
                    (NODE_GLOW, "glow_on", False),
                ):
                    if n_idx <= num:
                        try:
                            graph.SetNodeEnabled(n_idx, bool(st.get(key, fallback)))
                        except Exception:
                            pass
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
        scope="All",
        sync_master=False,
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

        src_uid = self.get_clip_uid(source_clip)
        src_cam = self.detect_clip_camera_hint(source_clip)
        drx_path = self.build_dynamic_drx_for_profile(template_label, camera_label, state=source_state)

        targets = self._iter_container_gradeable_items(
            container, scope=scope, src_uid=src_uid, src_cam=src_cam
        )

        synced_count = 0
        for dst in targets:
            dst_state = self.load_clip_state(dst)
            graph = dst.GetNodeGraph() if hasattr(dst, "GetNodeGraph") else None
            if sync_master and graph and os.path.isfile(drx_path):
                num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
                if num < TOTAL_PIPELINE_NODES or not dst_state.get("cst_ofx_ready"):
                    if hasattr(graph, "ApplyGradeFromDRX") and graph.ApplyGradeFromDRX(drx_path, 0):
                        dst_state["cst_ofx_ready"] = True
                        dst_state["template_id"] = source_state.get("template_id", "full_postprod")
                        dst_state["camera_profile"] = source_state.get("camera_profile", camera_label)
                        self.apply_node_labels(dst)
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
                for k in ("nr_on", "halation_on", "glow_on", "hsl_on", "tone_on", "lut_on"):
                    dst_state[k] = source_state[k]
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
CutFlow Studio v1.3.2 - Beginner-Friendly Darkroom Console UI (Fusion UIManager)

Upgrades in v1.3.2:
- Explicit native DaVinci Resolve choice: `Photo Album` (creates genuine `Sm2MpPhotoAlbumClip`
  with stacked-photos icon via Resolve's native Photo Album workflow, NEVER a Timeline!) vs
  `Timeline` (creates standard DaVinci Resolve Timeline).
- Pocket Grade & CopyCat-inspired workflow: 1-click `Pasang 12-Node + CST` (real ResolveFX CST IN &
  CST OUT + all 12 Node Labels), live Camera/Output CST switching, `Before / After` compare toggle,
  and 1-click `Restore` after Copy Preset.
- Radically simplified Tab 4 (`LUT`) with `CutFlow_xxxxxx` naming, live LUT selection, and 1-click
  `Simpan LUT` (`CutFlow_xxxxxx.cube`) for any manual or CopyCat grade.
- Simplified beginner-friendly menus & auto-live application across all tabs (no manual `Alt+S` or
  mandatory `Bake` clicks required).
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
# MEASURED DARKROOM QSS TOKENS (WCAG 2.2 AA/AAA VERIFIED - SEE DESIGN.MD)
# ==============================================================================
WINDOW_QSS = """
QWidget {
    background-color: #16171A;
    color: #F3F4F6;
    font-family: 'Segoe UI', 'SF Pro Text', sans-serif;
    font-size: 11px;
}
QTabBar::tab {
    background-color: #202227;
    color: #B8BEC9;
    border: 1px solid #656D7C;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    padding: 5px 10px;
    margin-right: 2px;
    font-weight: 600;
}
QTabBar::tab:hover {
    background-color: #262930;
    color: #F3F4F6;
}
QTabBar::tab:selected {
    background-color: #F5A524;
    color: #141517;
    border-color: #F5A524;
    font-weight: bold;
}
QTabBar::tab:focus {
    border: 1.5px solid #FBBF24;
}
QLineEdit, QComboBox, QTextEdit {
    background-color: #202227;
    color: #F3F4F6;
    border: 1px solid #6E7787;
    border-radius: 3px;
    padding: 2px 5px;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1.5px solid #F5A524;
    background-color: #262930;
}
QLineEdit:disabled, QComboBox:disabled {
    background-color: #1A1C20;
    color: #9AA3B2;
    border-color: #4B5260;
}
QSlider::groove:horizontal {
    border: 1px solid #656D7C;
    height: 5px;
    background: #202227;
    border-radius: 2px;
}
QSlider::sub-page:horizontal {
    background: #F5A524;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #F3F4F6;
    border: 1.5px solid #141517;
    width: 11px;
    margin: -4px 0;
    border-radius: 3px;
}
QSlider::handle:horizontal:hover, QSlider::focus {
    background: #FBBF24;
}
QCheckBox {
    spacing: 4px;
    color: #F3F4F6;
}
QCheckBox:focus {
    color: #FBBF24;
}
"""

BTN_ACCENT_QSS = (
    "QPushButton { background-color: #F5A524; color: #141517; border: 1px solid #F5A524; "
    "border-radius: 4px; padding: 4px 10px; font-weight: bold; } "
    "QPushButton:hover { background-color: #FBBF24; border-color: #FBBF24; } "
    "QPushButton:pressed { background-color: #D97706; } "
    "QPushButton:focus { border: 2px solid #F3F4F6; } "
    "QPushButton:disabled { background-color: #1A1C20; color: #9AA3B2; border-color: #4B5260; }"
)

BTN_SURFACE_QSS = (
    "QPushButton { background-color: #262930; color: #F3F4F6; border: 1px solid #656D7C; "
    "border-radius: 4px; padding: 4px 8px; font-weight: 600; } "
    "QPushButton:hover { background-color: #30343D; border-color: #9AA3B2; } "
    "QPushButton:pressed { background-color: #1D1F24; } "
    "QPushButton:focus { border: 1.5px solid #F5A524; } "
    "QPushButton:disabled { background-color: #1A1C20; color: #9AA3B2; border-color: #4B5260; }"
)

BTN_ACTIVE_TOGGLE_QSS = (
    "QPushButton { background-color: #29200E; color: #FDE68A; border: 1.5px solid #F5A524; "
    "border-radius: 4px; padding: 4px 8px; font-weight: bold; } "
    "QPushButton:hover { background-color: #362A12; } "
    "QPushButton:focus { border: 2px solid #F3F4F6; }"
)

BTN_MINI_RESET_QSS = (
    "QPushButton { background-color: #202227; color: #B8BEC9; border: 1px solid #656D7C; "
    "border-radius: 3px; padding: 1px 4px; font-weight: bold; font-size: 10px; } "
    "QPushButton:hover { background-color: #30343D; color: #F3F4F6; border-color: #F5A524; } "
    "QPushButton:focus { border: 1.5px solid #F5A524; }"
)

DIVIDER_QSS = "background-color: #2E323B; min-height: 1px; max-height: 1px;"
SECTION_LBL_QSS = "color: #F3F4F6; font-size: 11px; font-weight: bold;"
SECONDARY_LBL_QSS = "color: #B8BEC9; font-size: 11px;"
HINT_LBL_QSS = "color: #9AA3B2; font-size: 10px;"

PILL_STYLES = {
    "READY": "background-color: #11261E; color: #6EE7B7; border: 1px solid #10B981; border-radius: 3px; padding: 1px 6px; font-weight: bold; font-size: 10px;",
    "WARN": "background-color: #29200E; color: #FDE68A; border: 1px solid #F5A524; border-radius: 3px; padding: 1px 6px; font-weight: bold; font-size: 10px;",
    "IDLE": "background-color: #202227; color: #B8BEC9; border: 1px solid #656D7C; border-radius: 3px; padding: 1px 6px; font-weight: 600; font-size: 10px;",
}

ALERT_STYLES = {
    "INFO": "background-color: #1E2025; color: #D1D5DB; border: 1px solid #656D7C; border-radius: 4px; padding: 4px 8px; font-size: 11px;",
    "SUCCESS": "background-color: #11261E; color: #6EE7B7; border: 1px solid #10B981; border-radius: 4px; padding: 4px 8px; font-weight: 600; font-size: 11px;",
    "WARNING": "background-color: #29200E; color: #FDE68A; border: 1px solid #F5A524; border-radius: 4px; padding: 4px 8px; font-weight: 600; font-size: 11px;",
    "ERROR": "background-color: #2D1316; color: #FECACA; border: 1px solid #F87171; border-radius: 4px; padding: 4px 8px; font-weight: 600; font-size: 11px;",
}

ALERT_PREFIX = {
    "INFO": "INFO:",
    "SUCCESS": "SIAP:",
    "WARNING": "TIPS:",
    "ERROR": "CEK:",
}


class CutFlowPanelApp:
    """CutFlow Studio v1.3.2 Beginner-Friendly Darkroom Console Controller."""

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
        self._user_picked_sync_mode = False
        self._user_typed_album_name = False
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
        tip = tooltip or f"{label} ({spec['min']} s/d {spec['max']}, netral {txt_def})"

        return self.ui.HGroup({"Weight": 0, "Spacing": 4}, [
            self.ui.Label({
                "Text": label,
                "MinimumSize": [78, 22],
                "MaximumSize": [78, 22],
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
                "ToolTip": f"Ketik angka lalu tekan Enter ({tip})",
                "Weight": 0,
            }),
            self.ui.Button({
                "ID": reset_id,
                "Text": "R",
                "MinimumSize": [22, 22],
                "MaximumSize": [22, 22],
                "StyleSheet": BTN_MINI_RESET_QSS,
                "ToolTip": f"Kembalikan {label} ke {txt_def}",
                "Weight": 0,
            }),
        ])

    def _build_window(self):
        ui = self.ui
        return self.disp.AddWindow(
            {
                "ID": "CutFlowWin",
                "WindowTitle": f"{PLUGIN_NAME} v{PLUGIN_VERSION}",
                "Geometry": [100, 70, 405, 455],
                "MinimumSize": [368, 420],
                "StyleSheet": WINDOW_QSS,
            },
            [
                ui.VGroup({"Spacing": 5}, [
                    # ==========================================================
                    # HEADER ROW 1: ACTIVE CLIP/PHOTO + BEFORE/AFTER COMPARE
                    # ==========================================================
                    ui.HGroup({"Weight": 0, "Spacing": 5}, [
                        ui.Label({
                            "ID": "LblActiveTarget",
                            "Text": "Target: Pilih foto/klip di Media Pool",
                            "StyleSheet": "color: #F3F4F6; font-weight: bold; font-size: 11px;",
                            "Weight": 1,
                        }),
                        ui.Label({
                            "ID": "BadgeNodes",
                            "Text": "0/12 Node",
                            "StyleSheet": PILL_STYLES["WARN"],
                            "ToolTip": "Status 12-Node CutFlow (CST IN + Grading + CST OUT + LUT).",
                            "Weight": 0,
                        }),
                        ui.Button({
                            "ID": "BtnBeforeAfter",
                            "Text": "Before/After",
                            "MinimumSize": [82, 24],
                            "StyleSheet": BTN_SURFACE_QSS,
                            "ToolTip": "Bandingkan warna asli kamera (CST tetap aktif) vs hasil grading Anda.",
                            "Weight": 0,
                        }),
                        ui.Button({
                            "ID": "BtnRefreshTarget",
                            "Text": "Muat",
                            "MinimumSize": [44, 24],
                            "StyleSheet": BTN_SURFACE_QSS,
                            "ToolTip": "Baca ulang foto atau klip yang sedang dibuka di Resolve.",
                            "Weight": 0,
                        }),
                        ui.CheckBox({
                            "ID": "ChkAutoSync",
                            "Text": "Auto",
                            "Checked": True,
                            "ToolTip": "Otomatis mengikuti saat Anda berpindah foto/klip.",
                            "Weight": 0,
                        }),
                    ]),

                    # ==========================================================
                    # HEADER ROW 2: PHOTO ALBUM / TIMELINE CREATOR (NO FOLDERS!)
                    # Flow: Import Foto -> Select di Media Pool -> Isi Nama -> Buat Album
                    # ==========================================================
                    ui.HGroup({"Weight": 0, "Spacing": 4}, [
                        ui.ComboBox({
                            "ID": "CmbSyncTarget",
                            "MinimumSize": [102, 26],
                            "MaximumSize": [110, 26],
                            "ToolTip": "Pilih seperti di DaVinci Resolve: 'Photo Album' (objek Photo Album asli) atau 'Timeline'.",
                            "Weight": 0,
                        }),
                        ui.LineEdit({
                            "ID": "EdtAlbumName",
                            "PlaceholderText": "Ketik nama Photo Album...",
                            "MinimumSize": [115, 26],
                            "ToolTip": "1. Import foto ke Media Pool\n2. Select foto yang diinginkan\n3. Pilih Photo Album atau Timeline\n4. Isi nama lalu klik tombol '+ Buat'",
                            "Weight": 1,
                        }),
                        ui.Button({
                            "ID": "BtnSyncMedia",
                            "Text": "+ Photo Album",
                            "MinimumSize": [106, 26],
                            "StyleSheet": BTN_SURFACE_QSS,
                            "ToolTip": "Buat Photo Album asli DaVinci Resolve (bukan Timeline) atau Timeline sesuai pilihan di kiri.",
                            "Weight": 0,
                        }),
                    ]),

                    # ==========================================================
                    # 5 SIMPLE BEGINNER-FRIENDLY TABS
                    # ==========================================================
                    ui.TabBar({"ID": "MainTabs", "Weight": 0}),

                    ui.Stack({"ID": "MainStack", "Weight": 1}, [
                        # ======================================================
                        # TAB 0: SETUP (CST OTOMATIS & COPYCAT PRESET)
                        # ======================================================
                        ui.VGroup({"Spacing": 5}, [
                            ui.Label({
                                "Text": "1. Kamera & Ruang Warna (CST In / CST Out Otomatis)",
                                "StyleSheet": SECTION_LBL_QSS,
                                "Weight": 0,
                            }),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "Kamera",
                                    "MinimumSize": [68, 24],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.ComboBox({
                                    "ID": "CmbCamera",
                                    "MinimumSize": [160, 24],
                                    "ToolTip": "Profil kamera sumber untuk efek Color Space Transform pada Node 01 (CST IN).",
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
                                    "MinimumSize": [160, 24],
                                    "ToolTip": "Tujuan warna akhir pada Node 11 (CST OUT): Video Rec.709, Foto sRGB, atau Film Analog.",
                                    "Weight": 1,
                                }),
                            ]),
                            ui.Button({
                                "ID": "BtnApplyMaster",
                                "Text": "Pasang 12-Node + CST Berlabel",
                                "MinimumSize": [0, 28],
                                "StyleSheet": BTN_ACCENT_QSS,
                                "ToolTip": "1 klik memasang 12 Node lengkap dengan label fungsi tiap node serta efek CST IN & CST OUT asli.",
                                "Weight": 0,
                            }),

                            self._divider(),

                            ui.Label({
                                "Text": "2. Copy Preset dari Foto Referensi (CopyCat)",
                                "StyleSheet": SECTION_LBL_QSS,
                                "Weight": 0,
                            }),
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Button({
                                    "ID": "BtnPickRef",
                                    "Text": "Pilih Referensi...",
                                    "MinimumSize": [104, 25],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Pilih gambar/screenshot (JPG/PNG) yang warnanya ingin ditiru.",
                                    "Weight": 0,
                                }),
                                ui.Label({
                                    "ID": "LblRefName",
                                    "Text": "Belum ada gambar referensi",
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 1,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "Gaya Copy",
                                    "MinimumSize": [68, 24],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.ComboBox({
                                    "ID": "CmbCopyLutMode",
                                    "MinimumSize": [160, 24],
                                    "ToolTip": "Pilih apakah ingin hasil akurat penuh atau dicocokkan ke koleksi LUT CutFlow.",
                                    "Weight": 1,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "Kekuatan",
                                    "MinimumSize": [68, 24],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.Slider({
                                    "ID": "SldCopyStr",
                                    "Minimum": 10,
                                    "Maximum": 100,
                                    "Value": 85,
                                    "ToolTip": "Kekuatan tiruan warna (80-90% paling natural).",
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
                                    "Text": "Jaga Kulit",
                                    "Checked": True,
                                    "ToolTip": "Jaga warna kulit manusia tetap natural dan tidak ikut berubah ekstrem.",
                                    "Weight": 0,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Button({
                                    "ID": "BtnRunCopyPreset",
                                    "Text": "Copy Warna Referensi",
                                    "MinimumSize": [140, 28],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Ekstrak warna referensi menjadi slider yang bisa langsung di-tweak di Tab Dasar & Warna.",
                                    "Weight": 1,
                                }),
                                ui.Button({
                                    "ID": "BtnRestoreCopy",
                                    "Text": "Restore",
                                    "Enabled": False,
                                    "MinimumSize": [68, 28],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Kembalikan warna foto/klip ke kondisi sebelum Copy Warna dijalankan.",
                                    "Weight": 0,
                                }),
                            ]),
                            ui.Label({
                                "ID": "LblCopyRecipe",
                                "Text": "Tips: Sesudah Copy Warna, Anda bebas menggeser slider di Tab Dasar & Warna.",
                                "StyleSheet": HINT_LBL_QSS,
                                "WordWrap": True,
                                "Weight": 0,
                            }),
                            ui.VGap(0, 1),
                        ]),

                        # ======================================================
                        # TAB 1: DASAR (BEGINNER-FRIENDLY PRIMARY BALANCE)
                        # ======================================================
                        ui.VGroup({"Spacing": 5}, [
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Label({"Text": "Kunci:", "StyleSheet": SECONDARY_LBL_QSS, "Weight": 0}),
                                ui.CheckBox({"ID": "ChkLockWB", "Text": "WB", "ToolTip": "Kunci Node WHITE BALANCE"}),
                                ui.CheckBox({"ID": "ChkLockExp", "Text": "Exp", "ToolTip": "Kunci Node EXPOSURE"}),
                                ui.CheckBox({"ID": "ChkLockCon", "Text": "Con", "ToolTip": "Kunci Node CONTRAST"}),
                                ui.CheckBox({"ID": "ChkLockSat", "Text": "Sat", "ToolTip": "Kunci Node SATURATION"}),
                                ui.HGap(0, 1),
                                ui.Button({
                                    "ID": "BtnResetPrimary",
                                    "Text": "Reset Dasar",
                                    "MinimumSize": [84, 23],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Kembalikan seluruh slider Dasar ke angka netral.",
                                    "Weight": 0,
                                }),
                            ]),
                            self._divider(),
                            self._param_row("temp", "Temp (Suhu)", "SldTemp", "EdtTemp", "BtnResTemp",
                                            "Node 03 WHITE BALANCE: Kiri = Dingin/Biru, Kanan = Hangat/Kuning (netral 0)"),
                            self._param_row("tint", "Tint (Corak)", "SldTint", "EdtTint", "BtnResTint",
                                            "Node 03 WHITE BALANCE: Kiri = Hijau, Kanan = Pink/Magenta (netral 0)"),
                            self._param_row("exposure", "Exposure", "SldExp", "EdtExp", "BtnResExp",
                                            "Node 04 EXPOSURE: Terang / gelap keseluruhan gambar (netral +0.00)"),
                            self._param_row("offset", "Hitam (Matte)", "SldOff", "EdtOff", "BtnResOff",
                                            "Node 04 EXPOSURE: Angkat bayangan hitam pekat untuk efek pudar/matte (netral +0.000)"),
                            self._param_row("contrast", "Contrast", "SldCon", "EdtCon", "BtnResCon",
                                            "Node 05 CONTRAST: Pertegas perbedaan terang dan gelap (netral 1.000)"),
                            self._param_row("saturation", "Saturation", "SldSat", "EdtSat", "BtnResSat",
                                            "Node 06 SATURATION: Kepekatan warna (0 = Hitam Putih, 50 = Netral, 100 = Pekat)"),
                            ui.VGap(0, 1),
                        ]),

                        # ======================================================
                        # TAB 2: WARNA & FX (TONE, LIVE 8-CH HSL & FILM FX)
                        # ======================================================
                        ui.VGroup({"Spacing": 4}, [
                            ui.TabBar({"ID": "SubTabsToneHsl", "Weight": 0}),
                            ui.Stack({"ID": "SubStackToneHsl", "Weight": 1}, [
                                # --- SUB-PAGE 0: TONE CAHAYA (NODE 10) ---
                                ui.VGroup({"Spacing": 4}, [
                                    ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                        ui.CheckBox({"ID": "ChkTone", "Text": "Aktif", "Checked": True, "ToolTip": "Nyalakan/matikan Node 10 TONE."}),
                                        ui.CheckBox({"ID": "ChkLockTone", "Text": "Kunci", "ToolTip": "Kunci Node 10 TONE."}),
                                        ui.HGap(0, 1),
                                        ui.Button({
                                            "ID": "BtnBakeTone10",
                                            "Text": "Haluskan 4-Zona",
                                            "MinimumSize": [98, 23],
                                            "StyleSheet": BTN_SURFACE_QSS,
                                            "ToolTip": "Opsional: Pisahkan area Highlight & Shadow lebih halus di Node 10.",
                                            "Weight": 0,
                                        }),
                                        ui.Button({
                                            "ID": "BtnResetTone",
                                            "Text": "Reset",
                                            "MinimumSize": [52, 23],
                                            "StyleSheet": BTN_SURFACE_QSS,
                                            "ToolTip": "Reset seluruh slider Tone Cahaya ke 0.",
                                            "Weight": 0,
                                        }),
                                    ]),
                                    self._param_row("highlights", "Highlights", "SldHi", "EdtHi", "BtnResHi",
                                                    "Node 10 TONE: Area terang / langit"),
                                    self._param_row("shadows", "Shadows", "SldSh", "EdtSh", "BtnResSh",
                                                    "Node 10 TONE: Area bayangan gelap"),
                                    self._param_row("whites", "Whites", "SldWh", "EdtWh", "BtnResWh",
                                                    "Node 10 TONE: Titik paling putih"),
                                    self._param_row("blacks", "Blacks", "SldBl", "EdtBl", "BtnResBl",
                                                    "Node 10 TONE: Titik paling hitam"),
                                    self._param_row("vibrance", "Vibrance", "SldVib", "EdtVib", "BtnResVib",
                                                    "Node 10 TONE: Hidupkan warna pucat tanpa membuat kulit terlalu pekat"),
                                    ui.VGap(0, 1),
                                ]),

                                # --- SUB-PAGE 1: 8 WARNA HSL (NODE 09 - AUTO LIVE!) ---
                                ui.VGroup({"Spacing": 4}, [
                                    ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                        ui.CheckBox({"ID": "ChkHSL", "Text": "Aktif", "Checked": True, "ToolTip": "Nyalakan/matikan Node 09 HSL COLOR.", "Weight": 0}),
                                        ui.CheckBox({"ID": "ChkLockHSL", "Text": "Kunci", "ToolTip": "Kunci Node 09 HSL COLOR.", "Weight": 0}),
                                        ui.ComboBox({
                                            "ID": "CmbHslChannel",
                                            "MinimumSize": [110, 23],
                                            "ToolTip": "Pilih warna spesifik yang ingin diatur (langsung diterapkan otomatis!).",
                                            "Weight": 1,
                                        }),
                                        ui.Button({
                                            "ID": "BtnResetAllHSL",
                                            "Text": "Reset",
                                            "MinimumSize": [50, 23],
                                            "StyleSheet": BTN_SURFACE_QSS,
                                            "ToolTip": "Kembalikan seluruh 8 warna HSL ke netral.",
                                            "Weight": 0,
                                        }),
                                    ]),
                                    self._param_row("hsl_hue", "Geser Warna", "SldHslH", "EdtHslH", "BtnResHslH",
                                                    "Node 09 HSL COLOR: Geser rona warna terpilih (misal Biru -> Toska)"),
                                    self._param_row("hsl_sat", "Kepekatan", "SldHslS", "EdtHslS", "BtnResHslS",
                                                    "Node 09 HSL COLOR: Tambah atau kurangi saturasi warna terpilih"),
                                    self._param_row("hsl_lum", "Terang", "SldHslL", "EdtHslL", "BtnResHslL",
                                                    "Node 09 HSL COLOR: Terangkan atau gelapkan warna terpilih"),
                                    self._param_row("skin_prot", "Jaga Kulit", "SldSkinProt", "EdtSkinProt", "BtnResSkinProt",
                                                    "Node 09 HSL COLOR: Persentase pelindung warna kulit manusia (0-100%)"),
                                    ui.Label({
                                        "Text": "Perubahan 8 Warna otomatis diterapkan langsung ke Node 09 (HSL COLOR).",
                                        "StyleSheet": HINT_LBL_QSS,
                                        "Weight": 0,
                                    }),
                                    ui.VGap(0, 1),
                                ]),
                            ]),

                            self._divider(),
                            ui.HGroup({"Weight": 0, "Spacing": 6}, [
                                ui.CheckBox({"ID": "ChkNR", "Text": "Denoise", "ToolTip": "Node 02 DENOISE (NR): Penghalus bintik noise."}),
                                ui.CheckBox({"ID": "ChkHalation", "Text": "Halation", "ToolTip": "Node 07 HALATION: Pendaran merah-hangat ala film analog."}),
                                ui.CheckBox({"ID": "ChkGlow", "Text": "Glow", "ToolTip": "Node 08 GLOW: Cahaya lembut sinematik."}),
                                ui.HGap(0, 1),
                                ui.Button({
                                    "ID": "BtnToggle60fps",
                                    "Text": "60fps: OFF",
                                    "MinimumSize": [72, 23],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Matikan sementara efek berat (Denoise, Halation, Glow) agar playback lancar 60fps.",
                                    "Weight": 0,
                                }),
                            ]),
                        ]),

                        # ======================================================
                        # TAB 3 (TAB KE-4): LUT (ULTRA-SIMPLE CutFlow_xxxxxx UI!)
                        # ======================================================
                        ui.VGroup({"Spacing": 6}, [
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Label({
                                    "ID": "LblActiveLut",
                                    "Text": "LUT Aktif: (Belum dipasang)",
                                    "StyleSheet": SECTION_LBL_QSS,
                                    "Weight": 1,
                                }),
                                ui.CheckBox({
                                    "ID": "ChkLutOn",
                                    "Text": "Aktif",
                                    "Checked": True,
                                    "ToolTip": "Nyalakan atau matikan Node 12 CREATIVE LUT.",
                                    "Weight": 0,
                                }),
                                ui.CheckBox({
                                    "ID": "ChkLockLut",
                                    "Text": "Kunci",
                                    "ToolTip": "Kunci LUT agar tidak terganti saat Copy Preset / Batch Sync.",
                                    "Weight": 0,
                                }),
                                ui.Button({
                                    "ID": "BtnClearNode12",
                                    "Text": "Lepas",
                                    "MinimumSize": [52, 23],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Lepas LUT dari Node 12 (CREATIVE LUT).",
                                    "Weight": 0,
                                }),
                            ]),

                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "Kategori",
                                    "MinimumSize": [64, 25],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.ComboBox({
                                    "ID": "CmbLutCat",
                                    "MinimumSize": [160, 25],
                                    "ToolTip": "Pilih tema warna LUT CutFlow.",
                                    "Weight": 1,
                                }),
                            ]),

                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({
                                    "Text": "Pilih LUT",
                                    "MinimumSize": [64, 25],
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 0,
                                }),
                                ui.ComboBox({
                                    "ID": "CmbLutItem",
                                    "MinimumSize": [160, 25],
                                    "ToolTip": "Pilih LUT CutFlow_xxxxxx (otomatis langsung terpasang ke Node 12!).",
                                    "Weight": 1,
                                }),
                            ]),

                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Button({
                                    "ID": "BtnPrevLut",
                                    "Text": "< Sebelumnya",
                                    "MinimumSize": [88, 28],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Coba LUT sebelumnya.",
                                    "Weight": 0,
                                }),
                                ui.Button({
                                    "ID": "BtnApplyLut",
                                    "Text": "Pasang LUT",
                                    "MinimumSize": [110, 28],
                                    "StyleSheet": BTN_ACCENT_QSS,
                                    "ToolTip": "Pasang LUT CutFlow_xxxxxx terpilih ke Node 12 (CREATIVE LUT).",
                                    "Weight": 1,
                                }),
                                ui.Button({
                                    "ID": "BtnNextLut",
                                    "Text": "Berikutnya >",
                                    "MinimumSize": [88, 28],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Coba LUT berikutnya.",
                                    "Weight": 0,
                                }),
                            ]),

                            self._divider(),

                            ui.Label({
                                "Text": "Rekomendasi LUT Terdekat (Hasil Copy Preset):",
                                "StyleSheet": SECONDARY_LBL_QSS,
                                "Weight": 0,
                            }),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Button({
                                    "ID": "BtnMatch1",
                                    "Text": "#1 (Belum ada)",
                                    "Enabled": False,
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Rekomendasi LUT CutFlow ke-1 dari Copy Preset.",
                                }),
                                ui.Button({
                                    "ID": "BtnMatch2",
                                    "Text": "#2 -",
                                    "Enabled": False,
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Rekomendasi LUT CutFlow ke-2 dari Copy Preset.",
                                }),
                                ui.Button({
                                    "ID": "BtnMatch3",
                                    "Text": "#3 -",
                                    "Enabled": False,
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Rekomendasi LUT CutFlow ke-3 dari Copy Preset.",
                                }),
                            ]),

                            self._divider(),

                            ui.Label({
                                "Text": "Simpan Grade Jadi LUT Baru (Otomatis CutFlow_xxxxxx.cube):",
                                "StyleSheet": SECONDARY_LBL_QSS,
                                "Weight": 0,
                            }),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.LineEdit({
                                    "ID": "EdtPermLutName",
                                    "PlaceholderText": "Ketik nama (misal: Moody_Senja)...",
                                    "MinimumSize": [140, 25],
                                    "ToolTip": "Otomatis disimpan dengan format CutFlow_NamaAnda.cube.",
                                    "Weight": 1,
                                }),
                                ui.Button({
                                    "ID": "BtnSavePermLut",
                                    "Text": "Simpan LUT",
                                    "MinimumSize": [88, 25],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Simpan hasil Copy Preset atau racikan warna saat ini menjadi file CutFlow_xxxxxx.cube.",
                                    "Weight": 0,
                                }),
                            ]),
                            ui.VGap(0, 1),
                        ]),

                        # ======================================================
                        # TAB 4 (TAB KE-5): BATCH SYNC, PRESET & NODE LABELS
                        # ======================================================
                        ui.VGroup({"Spacing": 4}, [
                            ui.Label({
                                "Text": "Salin Warna ke Foto / Klip Lain di Album / Timeline",
                                "StyleSheet": SECTION_LBL_QSS,
                                "Weight": 0,
                            }),
                            ui.CheckBox({
                                "ID": "ChkSyncMaster",
                                "Text": "Pasang 12-Node + CST otomatis pada foto/klip tujuan",
                                "Checked": True,
                                "Weight": 0,
                            }),
                            ui.CheckBox({
                                "ID": "ChkSyncLight",
                                "Text": "Ikut Suhu & Terang (White Balance + Exposure)",
                                "Checked": False,
                                "ToolTip": "Centang jika pencahayaan seluruh foto/klip sama persis.",
                                "Weight": 0,
                            }),
                            ui.CheckBox({
                                "ID": "ChkSyncStyle",
                                "Text": "Ikut Gaya Warna & LUT (Contrast, Tone, HSL, FX, LUT)",
                                "Checked": True,
                                "Weight": 0,
                            }),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.ComboBox({"ID": "CmbSyncScope", "MinimumSize": [150, 25], "Weight": 1}),
                                ui.Button({
                                    "ID": "BtnRunSync",
                                    "Text": "Salin ke Semua",
                                    "MinimumSize": [104, 25],
                                    "StyleSheet": BTN_ACCENT_QSS,
                                    "ToolTip": "Terapkan warna ke seluruh foto di Photo Album atau klip di Timeline.",
                                    "Weight": 0,
                                }),
                            ]),

                            self._divider(),
                            ui.Label({"Text": "Simpan / Pakai Preset CutFlow", "StyleSheet": SECTION_LBL_QSS, "Weight": 0}),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.ComboBox({"ID": "CmbSavedPresets", "MinimumSize": [130, 24], "Weight": 1}),
                                ui.Button({"ID": "BtnLoadPreset", "Text": "Pakai", "MinimumSize": [52, 24], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                                ui.Button({"ID": "BtnDeletePreset", "Text": "Hapus", "MinimumSize": [52, 24], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.LineEdit({"ID": "EdtPresetName", "PlaceholderText": "Nama preset baru...", "MinimumSize": [130, 24], "Weight": 1}),
                                ui.Button({"ID": "BtnSavePreset", "Text": "Simpan", "MinimumSize": [72, 24], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                            ]),

                            self._divider(),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({"Text": "Daftar Label 12-Node Aktif", "StyleSheet": SECTION_LBL_QSS, "Weight": 1}),
                                ui.Button({"ID": "BtnRunDiag", "Text": "Cek Node", "MinimumSize": [68, 22], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                            ]),
                            ui.TextEdit({
                                "ID": "TxtDiag",
                                "ReadOnly": True,
                                "MinimumSize": [0, 62],
                                "StyleSheet": "font-family: 'Consolas', 'Courier New', monospace; font-size: 10px; background-color: #202227; color: #F3F4F6;",
                                "Weight": 1,
                            }),
                        ]),
                    ]),

                    # ==========================================================
                    # PERSISTENT STATUS FOOTER
                    # ==========================================================
                    ui.Label({
                        "ID": "LblAlertBanner",
                        "Text": "INFO: Import foto -> pilih di Media Pool -> isi nama Photo Album -> klik '+ Buat Album'.",
                        "StyleSheet": ALERT_STYLES["INFO"],
                        "WordWrap": True,
                        "MinimumSize": [0, 28],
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
            itm["MainTabs"].AddTab("Dasar")
            itm["MainTabs"].AddTab("Warna")
            itm["MainTabs"].AddTab("LUT")
            itm["MainTabs"].AddTab("Batch")
            itm["MainStack"].CurrentIndex = 0

            itm["SubTabsToneHsl"].AddTab("Tone Cahaya")
            itm["SubTabsToneHsl"].AddTab("8 Warna (HSL)")
            itm["SubStackToneHsl"].CurrentIndex = 0

            for _, label in SYNC_TARGET_MODES:
                itm["CmbSyncTarget"].AddItem(label)

            for cam in CAMERA_INPUT_PROFILES.keys():
                itm["CmbCamera"].AddItem(cam)

            for name in MASTER_TEMPLATES.keys():
                itm["CmbTemplate"].AddItem(name)

            itm["CmbCopyLutMode"].AddItem("Akurat Penuh (Slider + CutFlow LUT)")
            itm["CmbCopyLutMode"].AddItem("Cocokkan ke Koleksi LUT CutFlow")

            for _, label in HSL_CHANNELS:
                itm["CmbHslChannel"].AddItem(label)

            itm["CmbSyncScope"].AddItem("Semua Foto / Klip")
            itm["CmbSyncScope"].AddItem("Kamera Sama")
            itm["CmbSyncScope"].AddItem("Klip Ber-Flag")
        finally:
            self._updating_ui = False

        self._reload_lut_categories_combo()
        self._refresh_saved_presets_combo()

    def _reload_lut_categories_combo(self, keep_category=None):
        self._updating_ui = True
        try:
            self.itm["CmbLutCat"].Clear()
            self._cat_keys = self.catalog.get_category_names()
            for c_key in self._cat_keys:
                friendly = self.catalog.get_category_label(c_key)
                cnt = len(self.catalog.get_luts_in_category(c_key))
                self.itm["CmbLutCat"].AddItem(f"{friendly} ({cnt})")
            sel_idx = 0
            if keep_category and keep_category in self._cat_keys:
                sel_idx = self._cat_keys.index(keep_category)
            if self._cat_keys:
                self.itm["CmbLutCat"].CurrentIndex = sel_idx
        finally:
            self._updating_ui = False

        if self._cat_keys:
            self._populate_lut_items_for_category(self._cat_keys[sel_idx])

    def _selected_sync_target_mode(self):
        idx = max(0, min(len(SYNC_TARGET_MODES) - 1, int(self.itm["CmbSyncTarget"].CurrentIndex)))
        return SYNC_TARGET_MODES[idx][0]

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
            self.itm["CmbSavedPresets"].AddItem("(Belum ada preset)")
            self.itm["CmbSavedPresets"].Enabled = False
            self.itm["BtnLoadPreset"].Enabled = False
            self.itm["BtnDeletePreset"].Enabled = False

    # --------------------------------------------------------------------------
    # Live Target Context & Photo Album Header Updates
    # --------------------------------------------------------------------------
    @staticmethod
    def _truncate_text(text, limit=28):
        s = str(text or "")
        return s if len(s) <= limit else (s[: limit - 2] + "..")

    def _sync_media_bar_labels(self, ctx):
        mode_key = self._selected_sync_target_mode()
        sel_photo_cnt = len(ctx.get("selected_photo_items") or [])
        imp_photo_cnt = len(ctx.get("album_photo_items") or [])

        if mode_key == "video_timeline":
            self.itm["EdtAlbumName"].PlaceholderText = "Ketik nama Timeline..."
            self.itm["BtnSyncMedia"].Text = "+ Timeline"
        else:
            self.itm["EdtAlbumName"].PlaceholderText = "Ketik nama Photo Album..."
            if not self._user_typed_album_name:
                self._updating_ui = True
                try:
                    default_alb = ctx.get("suggested_album_name") or "Photo Album 1"
                    self.itm["EdtAlbumName"].Text = default_alb
                finally:
                    self._updating_ui = False

            typed = (self.itm["EdtAlbumName"].Text or "").strip()
            existing_names = set(ctx.get("existing_album_names") or [])
            if typed and typed in existing_names:
                self.itm["BtnSyncMedia"].Text = "+ Tambah Foto"
            else:
                self.itm["BtnSyncMedia"].Text = "+ Photo Album"

            if sel_photo_cnt > 0:
                self.itm["EdtAlbumName"].ToolTip = f"{sel_photo_cnt} foto terpilih di Media Pool siap dibuatkan Photo Album asli."
            elif imp_photo_cnt > 0:
                self.itm["EdtAlbumName"].ToolTip = f"{imp_photo_cnt} foto ter-import di Media Pool. Pilih foto lalu klik '{self.itm['BtnSyncMedia'].Text}'."

    def _update_header_badges(self, ctx):
        mode = ctx["mode"]
        if not self._user_picked_sync_mode:
            self._updating_ui = True
            try:
                if mode in ("PHOTO_ALBUM_SYNCED", "PHOTO_ALBUM_PENDING") or ctx.get("page") == "photo" or ctx.get("is_photo_clip"):
                    self.itm["CmbSyncTarget"].CurrentIndex = 0
                elif mode == "TIMELINE" or (ctx.get("folder_video_items") and not ctx.get("album_photo_items")):
                    self.itm["CmbSyncTarget"].CurrentIndex = 1
            finally:
                self._updating_ui = False

        self._sync_media_bar_labels(ctx)

        ncount = ctx["node_count"]
        if ncount >= TOTAL_PIPELINE_NODES:
            self.itm["BadgeNodes"].Text = "12 Node Siap"
            self.itm["BadgeNodes"].StyleSheet = PILL_STYLES["READY"]
        else:
            self.itm["BadgeNodes"].Text = f"{ncount}/12 Node"
            self.itm["BadgeNodes"].StyleSheet = PILL_STYLES["WARN"]

        sel_photos = len(ctx.get("selected_photo_items") or [])
        if ctx["clip"]:
            prefix = "Foto" if ctx.get("is_photo_clip") else "Klip"
            short_name = self._truncate_text(ctx["clip_name"], 22)
            sel_tag = f" ({sel_photos} dipilih)" if sel_photos > 0 else ""
            self.itm["LblActiveTarget"].Text = f"{prefix}: {short_name}{sel_tag}"
            self.itm["LblActiveTarget"].ToolTip = f"{prefix} Aktif: {ctx['clip_name']}"
        elif sel_photos > 0:
            self.itm["LblActiveTarget"].Text = f"Media Pool: {sel_photos} foto dipilih"
        elif ctx["album_photo_items"]:
            self.itm["LblActiveTarget"].Text = f"Media Pool: {len(ctx['album_photo_items'])} foto siap dipilih"
        elif ctx.get("folder_video_items"):
            self.itm["LblActiveTarget"].Text = f"Media Pool: {len(ctx['folder_video_items'])} video siap"
        else:
            self.itm["LblActiveTarget"].Text = "Target: Import foto/video ke Media Pool"

    def _reset_before_after_ui_button(self):
        self._before_preview_active = False
        self.itm["BtnBeforeAfter"].Text = "Before/After"
        self.itm["BtnBeforeAfter"].StyleSheet = BTN_SURFACE_QSS

    def refresh_target_context(self, initial=False, silent=False):
        ctx = self.bridge.inspect_media_context()
        self._update_header_badges(ctx)
        self._reset_before_after_ui_button()

        clip = ctx["clip"]
        if not clip and not initial and not silent and ctx.get("existing_album_names"):
            # User clicked 'Muat' after manually creating a Photo Album -> open/activate it automatically!
            if self.bridge.activate_existing_photo_album(switch_page=True):
                ctx = self.bridge.inspect_media_context()
                self._update_header_badges(ctx)
                clip = ctx["clip"]

        if not clip:
            self._active_clip_uid = "no_clip"
            if not initial and not silent:
                sel_cnt = len(ctx.get("selected_photo_items") or [])
                if sel_cnt > 0:
                    self.notify("INFO", f"{sel_cnt} foto terpilih. Ketik nama Photo Album di atas lalu klik '+ Photo Album'.")
                elif ctx["album_photo_items"]:
                    self.notify("INFO", f"Ada {len(ctx['album_photo_items'])} foto di Media Pool. Pilih foto, ketik nama album, lalu klik '+ Photo Album'.")
                else:
                    self.notify("WARNING", "Import beberapa foto atau video ke Media Pool terlebih dahulu.")
            self.run_diagnostics()
            return None

        self._active_clip_uid = ctx["clip_uid"]
        self.state = self.bridge.load_clip_state(clip)
        self.itm["BtnRestoreCopy"].Enabled = (self._active_clip_uid in self._pre_copy_backups)
        self._push_state_to_ui()
        self.run_diagnostics()

        if not initial and not silent:
            if ctx["node_count"] < TOTAL_PIPELINE_NODES:
                self.notify("INFO", f"'{ctx['clip_name']}' aktif. Klik 'Pasang 12-Node + CST Berlabel' untuk mulai grading.")
            else:
                self.notify("SUCCESS", f"'{ctx['clip_name']}' siap (12 Node Berlabel + CST aktif).")
        return clip

    def _ensure_active_clip_before_edit(self, auto_init_12nodes=False):
        ctx = self.bridge.inspect_media_context()
        auto_on = bool(self.itm["ChkAutoSync"].Checked)

        clip = ctx["clip"]
        if not clip:
            self._update_header_badges(ctx)
            self.notify("ERROR", "Pilih Photo Album atau Timeline di atas lalu klik '+ Photo Album' atau '+ Timeline' terlebih dahulu.")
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
            graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
            ncount = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0
            if ncount < TOTAL_PIPELINE_NODES:
                ok_m, _, _ = self.bridge.apply_or_initialize_12node_master(
                    self.itm["CmbTemplate"].CurrentText,
                    self.itm["CmbCamera"].CurrentText,
                    self.state,
                    auto_sync_album=False,
                    apply_template_fx_defaults=False,
                )
                if ok_m:
                    ctx = self.bridge.inspect_media_context()

        self._update_header_badges(ctx)
        container = ctx["photo_album"] if (ctx.get("page") == "photo" and ctx.get("photo_album")) else ctx["timeline"]
        return ctx["project"], (container or ctx["timeline"]), clip

    def _update_active_lut_banner(self):
        lut_val = self.state.get("lut_rel_path", "")
        if not lut_val:
            self.itm["LblActiveLut"].Text = "LUT Aktif: (Belum dipasang)"
            return
        matched = self.catalog.find_by_resolve_lut_value(lut_val)
        if matched:
            self.itm["LblActiveLut"].Text = f"LUT Aktif: {self._truncate_text(matched['cutflow_name'], 26)}"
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
            self.itm["LblActiveLut"].Text = f"LUT Aktif: {self._truncate_text(stem, 26)}"

    def _push_state_to_ui(self):
        self._updating_ui = True
        try:
            itm = self.itm
            s = self.state

            # Align Camera & Output dropdowns to clip's saved profile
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
    # Live Parameter Application Dispatcher (Auto-Inits 12-Node & Auto-Applies HSL!)
    # --------------------------------------------------------------------------
    def _apply_param_to_resolve(self, key, new_val):
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return

        if key in ("hsl_hue", "hsl_sat", "hsl_lum"):
            if self.state.get("lock_hsl"):
                self.notify("WARNING", "Node HSL COLOR sedang dikunci. Lepas centang Kunci terlebih dahulu.")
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
                self.notify("WARNING", "Node WHITE BALANCE dikunci. Lepas centang WB terlebih dahulu.")
                return
            self.bridge.apply_node03_wb(clip, self.state)
        elif key in ("exposure", "offset"):
            if self.state.get("lock_exp"):
                self.notify("WARNING", "Node EXPOSURE dikunci. Lepas centang Exp terlebih dahulu.")
                return
            self.bridge.apply_node04_exposure(clip, self.state)
        elif key in ("contrast", "pivot"):
            if self.state.get("lock_con"):
                self.notify("WARNING", "Node CONTRAST dikunci. Lepas centang Con terlebih dahulu.")
                return
            self.bridge.apply_node05_contrast(clip, self.state)
        elif key == "saturation":
            if self.state.get("lock_sat"):
                self.notify("WARNING", "Node SATURATION dikunci. Lepas centang Sat terlebih dahulu.")
                return
            self.bridge.apply_node06_saturation(clip, self.state)
        elif key == "skin_prot":
            if not self.state.get("lock_hsl"):
                self.bridge.apply_node09_hsl(clip, self.state, project=project)
        elif key in ("highlights", "shadows", "whites", "blacks", "vibrance"):
            if self.state.get("lock_tone"):
                self.notify("WARNING", "Node TONE dikunci. Lepas centang Kunci terlebih dahulu.")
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
            self.notify("ERROR", f"'{raw}' bukan angka valid ({spec['min']} s/d {spec['max']}).")
            self._push_state_to_ui()
            return

        val = max(spec["min"], min(spec["max"], parsed))
        self._apply_param_to_resolve(key, val)
        self.notify("INFO", f"Parameter diatur ke {spec['fmt'].format(val)}.")

    def _on_param_reset(self, key, sld_id, edt_id):
        spec = PARAM_SPECS[key]
        self._apply_param_to_resolve(key, spec["default"])
        self.notify("INFO", f"Parameter dikembalikan ke {spec['fmt'].format(spec['default'])}.")

    # --------------------------------------------------------------------------
    # Action Event Handlers
    # --------------------------------------------------------------------------
    def on_sync_media(self, ev):
        """Crash-safe wrapper: any exception is reported in the status bar instead of closing the plugin."""
        try:
            self._on_sync_media_impl(ev)
        except Exception as exc:
            try:
                self._updating_ui = False
                self.notify("ERROR", f"Gagal membuat Photo Album/Timeline: {exc}")
            except Exception:
                pass

    def _on_sync_media_impl(self, ev):
        mode = self._selected_sync_target_mode()
        typed_name = self.itm["EdtAlbumName"].Text.strip()

        if mode == "photo_album":
            # Auto-align Output CST to Photo Album (Foto sRGB) & Camera to Foto Kamera / HP (sRGB) when still default
            self._updating_ui = True
            try:
                tmpl_keys = list(MASTER_TEMPLATES.keys())
                if "Photo Album (Foto sRGB)" in tmpl_keys and self.itm["CmbTemplate"].CurrentIndex == 0:
                    self.itm["CmbTemplate"].CurrentIndex = tmpl_keys.index("Photo Album (Foto sRGB)")
                cam_keys = list(CAMERA_INPUT_PROFILES.keys())
                if "Foto Kamera / HP (sRGB)" in cam_keys and self.itm["CmbCamera"].CurrentIndex == 0:
                    self.itm["CmbCamera"].CurrentIndex = cam_keys.index("Foto Kamera / HP (sRGB)")
            finally:
                self._updating_ui = False

            ok, msg, _ = self.bridge.create_photo_album_from_imported(
                album_name=typed_name,
                add_to_existing=True,
                require_selection=False,
                switch_page=True,
            )
        else:
            ok, msg, _ = self.bridge.create_or_sync_video_timeline(
                timeline_name=typed_name,
                switch_page=True,
            )

        self._user_typed_album_name = False
        self.refresh_target_context(initial=False, silent=True)
        self.notify("SUCCESS" if ok else "ERROR", msg)

    def on_toggle_before_after(self, ev):
        _, _, clip = self.bridge.get_project_timeline_clip()
        if not clip:
            self.notify("WARNING", "Buka foto atau klip terlebih dahulu untuk membandingkan Before / After.")
            return
        self._before_preview_active = not self._before_preview_active
        ok = self.bridge.set_before_after_bypass(clip, self.state, bypass_grade=self._before_preview_active)
        if not ok:
            self._reset_before_after_ui_button()
            self.notify("WARNING", "Pasang 12-Node terlebih dahulu untuk melihat Before / After.")
            return
        if self._before_preview_active:
            self.itm["BtnBeforeAfter"].Text = "BEFORE (Asli)"
            self.itm["BtnBeforeAfter"].StyleSheet = BTN_ACTIVE_TOGGLE_QSS
            self.notify("INFO", "BEFORE: Menampilkan gambar asli kamera (CST IN & CST OUT tetap aktif). Klik lagi untuk kembali.")
        else:
            self._reset_before_after_ui_button()
            self.notify("SUCCESS", "AFTER: Seluruh hasil grading CutFlow kembali aktif.")

    def on_toggle_60fps(self, ev):
        _, container, _ = self.bridge.get_project_timeline_clip()
        if not container:
            self.notify("ERROR", "Belum ada Photo Album atau Video Timeline aktif.")
            return
        self._perf_60fps_active = not self._perf_60fps_active
        enable_fx = not self._perf_60fps_active
        n = self.bridge.set_global_performance_mode(container, enable_fx)
        if self._perf_60fps_active:
            self.itm["BtnToggle60fps"].Text = "60fps: ON"
            self.itm["BtnToggle60fps"].StyleSheet = BTN_ACTIVE_TOGGLE_QSS
            self.notify("INFO", f"Mode Ringan 60fps Aktif: Denoise, Halation & Glow dimatikan sementara pada {n} foto/klip.")
        else:
            self.itm["BtnToggle60fps"].Text = "60fps: OFF"
            self.itm["BtnToggle60fps"].StyleSheet = BTN_SURFACE_QSS
            self.notify("SUCCESS", f"Efek Film (Denoise, Halation & Glow) dipulihkan pada {n} foto/klip.")

    def on_camera_or_template_changed(self, ev=None):
        """Live CST update when user switches Camera or Output profile on an already-initialized 12-node clip."""
        if self._updating_ui:
            return
        _, _, clip = self.bridge.get_project_timeline_clip()
        if not clip:
            return
        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        ncount = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0
        if ncount >= TOTAL_PIPELINE_NODES:
            ok, level, msg = self.bridge.apply_or_initialize_12node_master(
                self.itm["CmbTemplate"].CurrentText,
                self.itm["CmbCamera"].CurrentText,
                self.state,
                auto_sync_album=False,
                apply_template_fx_defaults=True,
            )
            self._push_state_to_ui()
            self.run_diagnostics()
            self.notify(level, msg)

    def on_apply_master(self, ev):
        ok, level, msg = self.bridge.apply_or_initialize_12node_master(
            self.itm["CmbTemplate"].CurrentText,
            self.itm["CmbCamera"].CurrentText,
            self.state,
            auto_sync_album=bool(self.itm["ChkAutoSync"].Checked),
            sync_target_mode=self._selected_sync_target_mode(),
            album_name=self.itm["EdtAlbumName"].Text.strip(),
            apply_template_fx_defaults=True,
        )
        self.refresh_target_context(initial=False, silent=True)
        self.notify(level, msg)

    def on_bake_tone_node10(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return
        if self.state.get("lock_tone"):
            self.notify("WARNING", "Node TONE sedang dikunci.")
            return
        ok = self.bridge.bake_and_apply_node10_precision_lut(clip, self.state, project=project)
        self.bridge.save_clip_state(clip, self.state)
        self.notify(
            "SUCCESS" if ok else "ERROR",
            "Pemisahan 4-Zona halus dipasang ke Node 10 (TONE)." if ok else "Gagal menghaluskan kurva Node 10.",
        )

    def on_reset_tone(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return
        if self.state.get("lock_tone"):
            self.notify("WARNING", "Node TONE sedang dikunci.")
            return
        for k in ("highlights", "shadows", "whites", "blacks", "vibrance"):
            self.state[k] = 0.0
        self._push_state_to_ui()
        self.bridge.bake_and_apply_node10_precision_lut(clip, self.state, project=project)
        self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "Slider Tone Cahaya dikembalikan ke 0.")

    def on_reset_all_hsl(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return
        if self.state.get("lock_hsl"):
            self.notify("WARNING", "Node HSL COLOR sedang dikunci.")
            return
        self.state["hsl"] = make_default_hsl_dict()
        self.state["skin_prot"] = 50.0
        self._push_state_to_ui()
        self.bridge.apply_node09_hsl(clip, self.state, project=project)
        self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "Seluruh 8 warna di Node 09 (HSL COLOR) dikembalikan ke netral.")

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
            self.bridge.apply_node03_wb(clip, self.state)
            self.bridge.apply_node04_exposure(clip, self.state)
            self.bridge.apply_node05_contrast(clip, self.state)
            self.bridge.apply_node06_saturation(clip, self.state)
            self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "Pengaturan Dasar (WB, Exposure, Contrast, Saturation) dikembalikan ke netral.")

    def on_pick_reference(self, ev):
        path = self.fusion.RequestFile(
            "",
            "",
            {"FReqB_Saving": False, "FReqS_Title": "Pilih Foto Referensi Copy Preset (JPG / JPEG / PNG)"},
        )
        if path and os.path.exists(str(path)):
            self.selected_ref_path = str(path)
            base = os.path.basename(self.selected_ref_path)
            self.itm["LblRefName"].StyleSheet = "color: #6EE7B7; font-size: 11px; font-weight: bold;"
            self.itm["LblRefName"].Text = self._truncate_text(base, 26)
            self.itm["LblRefName"].ToolTip = self.selected_ref_path
            self.notify("INFO", f"Referensi '{base}' siap. Klik 'Copy Warna Referensi'.")

    def _update_top_match_buttons(self, matches):
        self._top_lut_matches = list(matches or [])
        btn_ids = ("BtnMatch1", "BtnMatch2", "BtnMatch3")
        for idx, bid in enumerate(btn_ids):
            if idx < len(self._top_lut_matches):
                m = self._top_lut_matches[idx]
                short = self._truncate_text(m["short_name"], 11)
                self.itm[bid].Text = f"#{idx + 1} {short}"
                self.itm[bid].ToolTip = f"Pasang {m['cutflow_name']} ({m['category_label']}) ke Node 12"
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
            self.notify("WARNING", "Node 12 CREATIVE LUT sedang dikunci.")
            return
        target = self._top_lut_matches[match_idx]
        self.state["lut_category"] = target["category"]
        self.state["lut_on"] = True
        self._updating_ui = True
        self.itm["ChkLutOn"].Checked = True
        self._updating_ui = False
        self.bridge.apply_node_toggles(clip, self.state)
        if self.bridge.apply_node12_lut(clip, target["abs_path"], self.state, project=project):
            self.bridge.save_clip_state(clip, self.state)
            self._push_state_to_ui()
            self.notify("SUCCESS", f"Rekomendasi #{match_idx + 1} '{target['cutflow_name']}' terpasang di Node 12.")
        else:
            self.notify("ERROR", "Gagal memasang LUT ke Node 12.")

    def on_run_copy_preset(self, ev):
        if not HAS_IMAGE_DEPS:
            self.notify("ERROR", f"Library numpy & pillow belum terpasang di {sys.executable}.")
            return
        if not self.selected_ref_path or not os.path.exists(self.selected_ref_path):
            self.notify("ERROR", "Klik 'Pilih Referensi...' lalu pilih gambar JPG/PNG terlebih dahulu.")
            return

        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not project or not clip:
            return

        clip_uid = self.bridge.get_clip_uid(clip)
        if clip_uid not in self._pre_copy_backups:
            self._pre_copy_backups[clip_uid] = copy.deepcopy(self.state)

        self.notify("INFO", "Menganalisis referensi warna & menyusun resep 12-Node...")
        uid_slug = sanitize_filename(clip_uid, 18)
        src_still = os.path.join(TEMP_DIR, f"src_base_{uid_slug}.png")
        if not self.bridge.export_clean_source_still(project, clip, src_still):
            self.notify("ERROR", "Gagal membaca gambar sumber. Buka foto/klip di Color Page lalu coba lagi.")
            return

        strength = max(0.10, min(1.00, self.itm["SldCopyStr"].Value / 100.0))
        protect_skin = bool(self.itm["ChkCopySkin"].Checked)
        lut_mode_idx = int(self.itm["CmbCopyLutMode"].CurrentIndex)  # 0 = Full Residual, 1 = Match CutFlow LUT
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
            self.notify("ERROR", f"Analisis Copy Warna gagal: {exc}")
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
                self.bridge.apply_node12_lut(clip, self.last_residual_lut, self.state, project=project)
            elif lut_mode_idx == 1 and top_matches:
                best = top_matches[0]
                self.state["lut_category"] = best["category"]
                self.state["lut_on"] = True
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
        self.itm["LblCopyRecipe"].Text = f"Resep: {res.get('recipe_summary', '')}"
        self._push_state_to_ui()
        self.run_diagnostics()
        self.notify("SUCCESS", "Copy Warna selesai! Cek Before/After di atas atau tweak slider di Tab Dasar & Warna.")

    def on_restore_pre_copy(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=False)
        if not clip:
            return
        clip_uid = self.bridge.get_clip_uid(clip)
        backup = self._pre_copy_backups.pop(clip_uid, None)
        if not backup:
            self.notify("INFO", "Tidak ada riwayat sebelum Copy Warna pada foto/klip ini.")
            self.itm["BtnRestoreCopy"].Enabled = False
            return

        self.state = copy.deepcopy(backup)
        if not self.state.get("lut_rel_path"):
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
        self.itm["LblCopyRecipe"].Text = "Warna awal sebelum Copy Warna telah dipulihkan."
        self._push_state_to_ui()
        self.notify("INFO", "Restore berhasil: warna sebelum Copy Warna telah dikembalikan.")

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
            self.notify("WARNING", "Ketik nama LUT terlebih dahulu (otomatis menjadi CutFlow_NamaAnda.cube).")
            return

        src_cube_to_save = ""
        # Bake full active grade (Primary + HSL + Tone + active Node 12 LUT) into a reusable CutFlow_xxxxxx.cube!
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
            self._reload_lut_categories_combo(keep_category="14_Custom_CutFlow")
        self.notify("SUCCESS" if ok else "ERROR", msg)

    def on_apply_selected_lut(self, ev=None):
        if self._updating_ui:
            return
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return
        if self.state.get("lock_lut"):
            self.notify("WARNING", "Node 12 CREATIVE LUT sedang dikunci.")
            return

        cat = self._selected_lut_category_key()
        sel_name = self.itm["CmbLutItem"].CurrentText
        entries = self.catalog.get_luts_in_category(cat)
        target = next((e for e in entries if e["cutflow_name"] == sel_name or e["filename"] == sel_name), None)
        if not target:
            self.notify("ERROR", "Pilih LUT dari daftar terlebih dahulu.")
            return

        self.state["lut_category"] = cat
        self.state["lut_on"] = True
        self._updating_ui = True
        self.itm["ChkLutOn"].Checked = True
        self._updating_ui = False
        self.bridge.apply_node_toggles(clip, self.state)

        if self.bridge.apply_node12_lut(clip, target["abs_path"], self.state, project=project):
            self.bridge.save_clip_state(clip, self.state)
            self._updating_ui = True
            self.itm["LblActiveLut"].Text = f"LUT Aktif: {self._truncate_text(target['cutflow_name'], 26)}"
            self._updating_ui = False
            self.notify("SUCCESS", f"'{target['cutflow_name']}' terpasang di Node 12 (CREATIVE LUT).")
        else:
            self.notify("ERROR", "Gagal memasang LUT. Buka Project Settings -> Color Management -> Update Lists.")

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
            self.notify("WARNING", "Node 12 CREATIVE LUT sedang dikunci.")
            return
        self.bridge.apply_node12_lut(clip, "", self.state, project=project)
        self.state["lut_rel_path"] = ""
        self.bridge.save_clip_state(clip, self.state)
        self._update_active_lut_banner()
        self.notify("INFO", "LUT pada Node 12 (CREATIVE LUT) dilepas.")

    def on_toggle_checks(self, ev):
        if self._updating_ui:
            return
        project, _, clip = self._ensure_active_clip_before_edit(auto_init_12nodes=True)
        if not clip:
            return
        self.state["nr_on"] = bool(self.itm["ChkNR"].Checked)
        self.state["halation_on"] = bool(self.itm["ChkHalation"].Checked)
        self.state["glow_on"] = bool(self.itm["ChkGlow"].Checked)
        self.state["hsl_on"] = bool(self.itm["ChkHSL"].Checked)
        self.state["tone_on"] = bool(self.itm["ChkTone"].Checked)
        self.state["lut_on"] = bool(self.itm["ChkLutOn"].Checked)

        self.bridge.apply_node07_08_postfx_fallbacks(clip, state=self.state, project=project)
        self.bridge.apply_node_toggles(clip, self.state)
        self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "Status aktif node diperbarui.")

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
        self.notify("INFO", "Kunci pengaman node diperbarui.")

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
        if count > 0:
            self.notify("SUCCESS", f"Selesai! Warna berhasil disalin ke {count} foto/klip lain.")
        else:
            self.notify("WARNING", "Tidak ada foto/klip lain di dalam Photo Album atau Timeline ini.")

    def on_save_preset(self, ev):
        raw_name = self.itm["EdtPresetName"].Text.strip()
        if not raw_name:
            self.notify("WARNING", "Ketik nama preset baru terlebih dahulu.")
            return
        safe = sanitize_filename(raw_name, 48)
        out_path = os.path.join(PRESETS_DIR, f"{safe}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)
        self._refresh_saved_presets_combo()
        self.itm["EdtPresetName"].Text = ""
        self.notify("SUCCESS", f"Preset '{safe}' tersimpan.")

    def on_load_preset(self, ev):
        if not self.itm["BtnLoadPreset"].Enabled:
            return
        name = self.itm["CmbSavedPresets"].CurrentText
        if not name or name.startswith("("):
            return
        path = os.path.join(PRESETS_DIR, f"{name}.json")
        if not os.path.exists(path):
            self.notify("ERROR", f"Preset '{name}' tidak ditemukan.")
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
        for k in ("nr_on", "halation_on", "glow_on", "hsl_on", "tone_on", "lut_on"):
            if k in loaded:
                self.state[k] = loaded[k]
        if not self.state.get("lock_lut") and loaded.get("lut_rel_path"):
            self.state["lut_rel_path"] = loaded["lut_rel_path"]
            self.state["lut_category"] = loaded.get("lut_category", "")

        self._push_state_to_ui()
        if clip:
            self.bridge.apply_all_unlocked_nodes(clip, self.state, project=project)
            self.bridge.save_clip_state(clip, self.state)
        self.notify("SUCCESS", f"Preset '{name}' diterapkan.")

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
                self.notify("INFO", f"Preset '{name}' dihapus.")
            except OSError as exc:
                self.notify("ERROR", f"Gagal menghapus preset: {exc}")

    def run_diagnostics(self, ev=None):
        ctx = self.bridge.inspect_media_context()
        lines = [
            f"CutFlow v{PLUGIN_VERSION} | {self.catalog.total_count()} Koleksi CutFlow_xxxxxx.cube",
            f"CopyCat Engine : {'SIAP (numpy + pillow)' if HAS_IMAGE_DEPS else 'BELUM -> pip install numpy pillow'}",
            f"CST In / Out   : ResolveFX Color Space Transform + Label 12-Node",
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

        def on_sync_target_picked(ev):
            if self._updating_ui:
                return
            self._user_picked_sync_mode = True
            self._user_typed_album_name = False
            if self._selected_sync_target_mode() == "video_timeline":
                self._updating_ui = True
                self.itm["EdtAlbumName"].Text = ""
                self._updating_ui = False
            self._sync_media_bar_labels(self.bridge.inspect_media_context())

        def on_album_name_edited(ev):
            if not self._updating_ui:
                self._user_typed_album_name = True
                self._sync_media_bar_labels(self.bridge.inspect_media_context())

        on.CmbSyncTarget.CurrentIndexChanged = on_sync_target_picked
        on.EdtAlbumName.TextChanged = on_album_name_edited
        on.BtnSyncMedia.Clicked = self.on_sync_media
        on.BtnBeforeAfter.Clicked = self.on_toggle_before_after
        on.BtnToggle60fps.Clicked = self.on_toggle_60fps
        on.BtnRefreshTarget.Clicked = lambda ev: self.refresh_target_context(initial=False, silent=False)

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
            # Live preview on selection if an active clip is open!
            _, _, active_clip = self.bridge.get_project_timeline_clip()
            if active_clip:
                self.on_apply_selected_lut()

        on.CmbLutCat.CurrentIndexChanged = on_cat_changed
        on.CmbLutItem.CurrentIndexChanged = on_lut_item_picked
        on.BtnApplyLut.Clicked = self.on_apply_selected_lut
        on.BtnPrevLut.Clicked = lambda ev: self._step_lut(-1)
        on.BtnNextLut.Clicked = lambda ev: self._step_lut(1)
        on.BtnClearNode12.Clicked = self.on_clear_node12

        for chk_id in ("ChkNR", "ChkHalation", "ChkGlow", "ChkHSL", "ChkTone", "ChkLutOn"):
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
        print("[CutFlow Studio] Jalankan script ini dari dalam DaVinci Resolve 21 Studio (Workspace -> Scripts).")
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
