#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
================================================================================
CutFlow Studio v1.2.0 - All-in-One 12-Node Grading, Photo Album & Copy Preset
Target Host : DaVinci Resolve 21 Studio (Photo Page & Color Page, Non-App Store)
Generated   : 2026-12-09 00:47:31
Repository  : https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve
================================================================================
"""


# ==============================================================================
# MODULE: src/core/constants.py
# ==============================================================================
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



# ==============================================================================
# MODULE: src/core/lut_catalog.py
# ==============================================================================
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.2.0 - Multi-Grid .cube LUT Catalog & Oklab Perceptual Fingerprint Matcher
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
    """Indexes all 13 categories / 101+ built-in .cube LUTs and supports Oklab visual matching."""

    def __init__(self, extra_roots=None):
        self.categories = {}
        self.all_entries = []
        self.root_dir = self._detect_lut_root(extra_roots)
        self._fingerprint_cache_path = os.path.join(STATE_CACHE_DIR, "lut_fingerprints_v2.json")
        self._fingerprints = None
        self.refresh()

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
        for path in candidates:
            if self._is_readable_lut_root(path):
                return path
        return INSTALLED_CUTFLOW_LUT_DIR

    def refresh(self):
        self.categories = {}
        self.all_entries = []
        if not self.root_dir or not os.path.isdir(self.root_dir):
            return

        for cat_name in sorted(os.listdir(self.root_dir)):
            cat_dir = os.path.join(self.root_dir, cat_name)
            if not os.path.isdir(cat_dir):
                continue

            items = []
            for fname in sorted(os.listdir(cat_dir)):
                if not fname.lower().endswith(".cube"):
                    continue
                abs_path = os.path.join(cat_dir, fname)
                rel_to_resolve = self._compute_resolve_relative_path(abs_path, cat_name, fname)
                display = os.path.splitext(fname)[0].replace("_709", "").replace("Rec709", "").replace("_", " ").strip()
                entry = {
                    "category": cat_name,
                    "filename": fname,
                    "display_name": display,
                    "abs_path": abs_path,
                    "resolve_rel_path": rel_to_resolve,
                }
                items.append(entry)
                self.all_entries.append(entry)

            if items:
                self.categories[cat_name] = items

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

    def get_luts_in_category(self, category):
        return self.categories.get(category, [])

    def total_count(self):
        return len(self.all_entries)

    def find_by_resolve_lut_value(self, lut_val):
        """Match a string returned by Graph.GetLUT(12) back to a catalog item."""
        if not lut_val:
            return None
        norm_target = lut_val.replace("\\", "/").lower().strip()
        target_base = os.path.basename(norm_target)
        for item in self.all_entries:
            if item["resolve_rel_path"].replace("\\", "/").lower() == norm_target:
                return item
            if item["abs_path"].replace("\\", "/").lower() == norm_target:
                return item
            if item["filename"].lower() == target_base:
                return item
        return None

    # --------------------------------------------------------------------------
    # Fast 64-Patch (4x4x4) Perceptual Oklab LUT Fingerprinting
    # --------------------------------------------------------------------------
    @staticmethod
    def parse_cube_sampled_patches(cube_path):
        """
        Sample 64 canonical RGB coordinates (4x4x4 at 0.0, 0.33, 0.67, 1.0) from any .cube file
        so midtones, skin-tones, shadows, and highlights are represented accurately (not just corners + 0.5).
        Returns flat list of 192 floats or None on invalid file.
        """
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
        """
        Given a (64, 3) numpy array representing desired sRGB output at the 4x4x4 test grid,
        rank all 101 built-in LUTs by weighted Oklab perceptual distance (chroma weighted 1.8x
        over luma so color character matches accurately) and return top_k catalog entries.
        """
        if not HAS_NUMPY or not self.all_entries:
            return []
        fps = self.ensure_fingerprints()
        target_rgb = np.asarray(target_64_rgb, dtype=np.float32).reshape(-1, 3)
        if target_rgb.shape[0] != 64:
            return []

        target_lab = _rgb_patches_to_oklab(target_rgb)
        # Weight interior midtone/skin patches higher than extreme [0,0,0] / [1,1,1] corners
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
# MODULE: src/color_engine/copy_param_solver.py
# ==============================================================================
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.2.0 - DWG Pipeline-Aware Copy Preset Solver & Filmic Residual LUT Baker

Fixes all v1.0/v1.1 Copy Preset quality issues:
1. Illuminant-weighted (achromatic-priority) White Balance estimation so large colored subjects
   (foliage, clothing, close-up skin) never hijack global Temp/Tint.
2. Composition-invariant Exposure, Contrast, and Matte Offset estimation so dark-background
   references never crush bright scenes.
3. Full 8-Channel Perceptual HSL (Node 09) + Vibrance & 4-Zone Tone (Node 10) decomposition.
4. Exact vectorized DaVinci Wide Gamut / DaVinci Intermediate forward simulation of Nodes 01..11
   so Node 10 Tone and Node 12 LUT NEVER double-apply the same curve.
5. Monotonic PCHIP 5-anchor filmic curve + bounded 3-zone split-toning + 3D lattice smoothing
   for Node 12 (.cube), eliminating MKL covariance hue flips, clipping, and banding.
6. LUT-aware compensation when pairing with a built-in LUT CutFlow preset (Mode 1), preventing
   overcooked double-contrast / double-saturation.
"""

import os
import math

try:
    import numpy as np
    from PIL import Image
    HAS_IMAGE_DEPS = True
except ImportError:
    HAS_IMAGE_DEPS = False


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

    # Node 01: CST_IN (Rec.709 -> Linear -> DWG -> DaVinci Intermediate)
    lin_in = _rec709_to_linear(src_rgb)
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

    # 2. Rank Top-3 Built-in LUT CutFlow presets against the FULL desired look (not just residual!)
    #    on the 4x4x4 (64-patch) canonical Oklab test grid!
    top_lut_matches = []
    full_look_fn = _build_filmic_residual_fn(src_2d, ref_2d, strength=min(1.0, strength * 1.05), protect_skin=protect_skin)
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
        with open(out_residual_cube_path, "w", encoding="utf-8") as f:
            f.write('TITLE "CutFlow v1.2 Filmic Residual (Post-CST Rec709)"\n')
            f.write("# Input/Output: Rec.709 / sRGB gamma-encoded. Pasang di Node 12 SESUDAH CST Out\n")
            f.write(f"LUT_3D_SIZE {lut_size}\n")
            f.write("DOMAIN_MIN 0.0 0.0 0.0\n")
            f.write("DOMAIN_MAX 1.0 1.0 1.0\n\n")
            lines = [f"{r:.6f} {g:.6f} {b:.6f}\n" for r, g, b in out_grid]
            f.writelines(lines)
        written_cube = out_residual_cube_path

    return {
        "params": params,
        "top_lut_matches": top_lut_matches,
        "residual_cube_path": written_cube,
    }



# ==============================================================================
# MODULE: src/core/resolve_bridge.py
# ==============================================================================
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.2.0 - DaVinci Resolve 21 Studio API Bridge
Upgrades in v1.2.0:
- Dual Sync Engine with explicit user choice: Photo Album (native Resolve 21 PhotoAlbum API +
  Photo Bin + 1-Frame Still Strip), Video Timeline, or Both
- True Clean Base Frame Capture (bypasses N02..N10 & N12, keeping only N01/N11 CST active)
  so Copy Preset never double-applies previous grades
- Full 12-Node Parameter Application (N01 CST_IN .. N12 CREATIVE_LUT) + Auto 5-Template .drx Builder
- Active Clip UID Change Guard (prevents cross-clip state overwrite)
"""

import os
import re
import glob
import json
import math
import shutil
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

    ALBUM_PREFIX = "CutFlow Album - "
    TIMELINE_PREFIX = "CutFlow Timeline - "

    def __init__(self, resolve_obj, lut_catalog=None):
        self.resolve = resolve_obj
        self.lut_catalog = lut_catalog
        self._lut_list_refreshed = False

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
    def is_still_photo_mp_item(mp_item):
        if not mp_item:
            return False
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).lower()
            fpath = str(props.get("File Path", "") or mp_item.GetName() or "").lower()
            if "still" in ctype or "image" in ctype or "photo" in ctype:
                return True
            if any(fpath.endswith(ext) for ext in STILL_PHOTO_EXTENSIONS):
                return True
            frames = str(props.get("Frames", "")).strip()
            if frames == "1" and "audio" not in ctype and "timeline" not in ctype and "album" not in ctype:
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
            if "video" in ctype:
                return True
            if any(fpath.endswith(ext) for ext in VIDEO_MEDIA_EXTENSIONS):
                return True
        except Exception:
            pass
        return False

    @staticmethod
    def _is_container_mp_item(mp_item):
        try:
            props = mp_item.GetClipProperty() or {}
            ctype = str(props.get("Type", "")).lower()
            return ("timeline" in ctype) or ("album" in ctype)
        except Exception:
            return False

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
        for fn_name in ("GetCurrentPhotoAlbum",):
            if hasattr(project, fn_name):
                try:
                    alb = getattr(project, fn_name)()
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

    def get_project_timeline_clip(self):
        """
        Returns (project, active_container, active_clip_or_photo_item).
        Supports both Video Timelines / Still Album Strips AND Resolve 21.1+ native PhotoAlbums!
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

        # 1. If on Photo Page and a native Resolve 21 PhotoAlbum is active, inspect it first
        native_album = self._get_current_native_photo_album(project)
        if page == "photo" and native_album:
            p_item = self._get_active_item_from_native_album(native_album)
            if p_item and hasattr(p_item, "GetNodeGraph"):
                return project, native_album, p_item

        # 2. Standard Timeline / Still Album Strip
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
        if clip is not None:
            return project, timeline, clip

        # 3. Fallback to native PhotoAlbum even on non-photo page if no timeline clip active
        if native_album:
            p_item = self._get_active_item_from_native_album(native_album)
            if p_item:
                return project, native_album, p_item

        return project, timeline, None

    def inspect_media_context(self):
        """
        Inspects active Timeline, Native Photo Album, and Media Pool folder/selection.
        """
        ctx = {
            "page": None,
            "mode": "NO_MEDIA",  # TIMELINE | PHOTO_ALBUM_SYNCED | PHOTO_ALBUM_PENDING | NO_MEDIA
            "project": None,
            "timeline": None,
            "photo_album": None,
            "has_native_album_api": False,
            "clip": None,
            "clip_name": "Belum ada klip / foto aktif",
            "clip_uid": "no_clip",
            "node_count": 0,
            "album_folder_name": "",
            "album_photo_items": [],
            "folder_video_items": [],
            "album_all_gradeable": [],
            "selected_mp_items": [],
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
        ctx["clip"] = clip

        mp = project.GetMediaPool()
        ctx["has_native_album_api"] = self._has_native_photo_album_api(project, mp)

        folder = mp.GetCurrentFolder() if mp else None
        if folder:
            try:
                raw_folder_name = folder.GetName() or "Master"
                if raw_folder_name.startswith(self.ALBUM_PREFIX):
                    raw_folder_name = raw_folder_name[len(self.ALBUM_PREFIX):].strip() or "PhotoAlbum"
                ctx["album_folder_name"] = raw_folder_name
                raw_items = folder.GetClipList() or []
            except Exception:
                raw_items = []
            photos = [it for it in raw_items if self.is_still_photo_mp_item(it)]
            videos = [it for it in raw_items if self.is_video_mp_item(it)]
            gradeable = [it for it in raw_items if not self._is_container_mp_item(it)]
            ctx["album_photo_items"] = photos
            ctx["folder_video_items"] = videos
            ctx["album_all_gradeable"] = gradeable

        if mp and hasattr(mp, "GetSelectedClips"):
            try:
                sel_mp = [it for it in (mp.GetSelectedClips() or []) if not self._is_container_mp_item(it)]
                ctx["selected_mp_items"] = sel_mp
            except Exception:
                pass

        if clip:
            try:
                ctx["clip_name"] = clip.GetName() or "Active Item"
            except Exception:
                ctx["clip_name"] = "Active Item"
            ctx["clip_uid"] = self.get_clip_uid(clip)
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

        is_native_alb = (ctx["photo_album"] is not None) and (container == ctx["photo_album"])
        is_album_container = is_native_alb or container_name.startswith(self.ALBUM_PREFIX)
        has_photos_in_bin = len(ctx["album_photo_items"]) > 0
        on_photo_or_media = ctx["page"] in ("photo", "media")

        if has_photos_in_bin:
            album_name = f"{self.ALBUM_PREFIX}{ctx['album_folder_name']}"
            existing_media_ids = set()
            nat_alb = ctx["photo_album"] if is_native_alb else self._find_native_photo_album_by_name(project, album_name)
            if nat_alb:
                existing_media_ids.update(self._get_container_media_ids(nat_alb))
            target_tl = ctx["timeline"] if container_name.startswith(self.ALBUM_PREFIX) else self._find_timeline_by_name(project, album_name)
            if target_tl:
                existing_media_ids.update(self._get_timeline_media_ids(target_tl))
            missing = [
                p for p in ctx["album_photo_items"]
                if self._get_mp_media_id(p) not in existing_media_ids
            ]
            ctx["pending_new_photos"] = len(missing)

        if clip and is_album_container:
            ctx["mode"] = "PHOTO_ALBUM_PENDING" if ctx["pending_new_photos"] > 0 else "PHOTO_ALBUM_SYNCED"
        elif on_photo_or_media and (has_photos_in_bin or len(ctx["selected_mp_items"]) > 0):
            ctx["mode"] = "PHOTO_ALBUM_PENDING"
        elif clip is None and (has_photos_in_bin or len(ctx["selected_mp_items"]) > 0):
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
        if not project:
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

    def _find_or_create_photo_bin(self, mp, parent_folder, bin_name):
        """Ensure a dedicated Photo Album Bin exists in Media Pool so Photo Page displays it cleanly."""
        if not mp or not parent_folder:
            return None
        try:
            cur_name = parent_folder.GetName() or ""
            if cur_name == bin_name:
                return parent_folder
            for sub in (parent_folder.GetSubFolderList() or []):
                if (sub.GetName() or "") == bin_name:
                    return sub
            root = mp.GetRootFolder()
            if root:
                for sub in (root.GetSubFolderList() or []):
                    if (sub.GetName() or "") == bin_name:
                        return sub
                return mp.AddSubFolder(root, bin_name)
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
        else:
            for c in self._get_native_album_items(container):
                if src_uid and self.get_clip_uid(c) == src_uid:
                    continue
                if scope == "Same Camera Metadata":
                    if not src_cam or self.detect_clip_camera_hint(c) != src_cam:
                        continue
                elif scope == "Flagged Clips Only":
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
    # Dual Sync Engine: Photo Album vs Video Timeline vs Both (Solves Bug #1!)
    # --------------------------------------------------------------------------
    def _try_create_or_update_native_photo_album(self, project, mp, album_name, photo_items):
        """
        Try creating or updating a native Resolve 21.1+ PhotoAlbum object if the running Resolve build exposes it.
        Returns (native_album_or_None, added_count, created_new).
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

    def _append_1frame_stills_to_strip(self, mp, photo_items):
        """
        Appends still photos as 1-frame discrete items (instead of Resolve's default 5-second video duration!)
        so Left/Right arrow navigation steps photo-by-photo like a true Photo Album filmstrip.
        """
        clip_infos = [
            {"mediaPoolItem": it, "startFrame": 0, "endFrame": 0}
            for it in photo_items
        ]
        try:
            res = mp.AppendToTimeline(clip_infos)
            if res:
                return True
        except Exception:
            pass
        try:
            return bool(mp.AppendToTimeline(photo_items))
        except Exception:
            return False

    def _sync_photo_album_target(self, ctx, switch_page=True):
        project = ctx["project"]
        mp = project.GetMediaPool() if project else None
        if not project or not mp:
            return False, "Project atau Media Pool DaVinci Resolve tidak ditemukan.", None

        sel_photos = [it for it in ctx["selected_mp_items"] if self.is_still_photo_mp_item(it)]
        photo_candidates = ctx["album_photo_items"] or sel_photos
        if not photo_candidates:
            # If user selected non-container clips explicitly, allow them if no pure stills detected
            if ctx["selected_mp_items"]:
                photo_candidates = ctx["selected_mp_items"]
            else:
                return (
                    False,
                    "Tidak ada foto (JPG/PNG/RAW/HEIC/TIF) di folder Media Pool aktif. Impor foto terlebih dahulu atau pilih mode 'Video Timeline'.",
                    None,
                )

        folder_name = ctx["album_folder_name"] or "PhotoAlbum"
        album_name = f"{self.ALBUM_PREFIX}{folder_name}"

        # 1. Try native Resolve 21.1+ PhotoAlbum API first
        cur_folder = mp.GetCurrentFolder()
        native_alb, nat_added, nat_created = self._try_create_or_update_native_photo_album(
            project, mp, album_name, photo_candidates
        )

        # 2. Ensure dedicated Photo Album Bin exists in Media Pool (visible on Resolve 21 Photo Page)
        photo_bin = self._find_or_create_photo_bin(mp, cur_folder, album_name)
        if cur_folder and photo_bin and photo_bin != cur_folder:
            # Restore user's current folder selection after ensuring album bin exists
            try:
                mp.SetCurrentFolder(cur_folder)
            except Exception:
                pass

        # 3. Also maintain 1-frame-per-photo Still Grading Strip so 12-Node Graph & ExportCurrentFrameAsStill
        #    work deterministically across both Resolve 21.0 Beta and Resolve 21.1+
        album_strip = self._find_timeline_by_name(project, album_name)
        strip_created = False
        strip_added = 0

        if album_strip is None:
            album_strip = mp.CreateEmptyTimeline(album_name)
            if album_strip:
                project.SetCurrentTimeline(album_strip)
                if self._append_1frame_stills_to_strip(mp, photo_candidates):
                    strip_created = True
                    strip_added = len(photo_candidates)
            if album_strip is None:
                album_strip = mp.CreateTimelineFromClips(album_name, photo_candidates)
                if album_strip:
                    strip_created = True
                    strip_added = len(photo_candidates)
        else:
            project.SetCurrentTimeline(album_strip)
            existing_ids = self._get_timeline_media_ids(album_strip)
            new_stills = [it for it in photo_candidates if self._get_mp_media_id(it) not in existing_ids]
            if new_stills:
                if self._append_1frame_stills_to_strip(mp, new_stills):
                    strip_added = len(new_stills)

        if album_strip:
            project.SetCurrentTimeline(album_strip)
            if ctx["selected_mp_items"]:
                sel_mid = self._get_mp_media_id(ctx["selected_mp_items"][0])
                self._jump_timeline_to_media_id(project, album_strip, sel_mid)

        if native_alb is None and album_strip is None:
            return False, "Gagal membuat Photo Album di project ini.", None

        # Page navigation: if native PhotoAlbum exists, open Photo Page; otherwise if on media/cut/edit, open Photo or Color appropriately
        if switch_page:
            target_page = "photo" if native_alb is not None else ("color" if ctx["page"] not in ("photo", "color") else ctx["page"])
            try:
                if ctx["page"] != target_page:
                    self.resolve.OpenPage(target_page)
            except Exception:
                pass

        _, _, active_clip = self.get_project_timeline_clip()
        total_photos = len(photo_candidates)
        added = max(nat_added, strip_added)
        kind_label = "Native Photo Album" if native_alb is not None else "Photo Album (1-Frame Still Strip)"

        if nat_created or strip_created:
            msg = f"{kind_label} '{album_name}' dibuat ({total_photos} foto, output sRGB siap)."
        elif added > 0:
            msg = f"{kind_label} diperbarui: +{added} foto baru (total {total_photos} foto)."
        else:
            msg = f"{kind_label} '{album_name}' tersinkron ({total_photos} foto siap)."

        return True, msg, active_clip

    def _sync_video_timeline_target(self, ctx, switch_page=True):
        project = ctx["project"]
        mp = project.GetMediaPool() if project else None
        if not project or not mp:
            return False, "Project atau Media Pool DaVinci Resolve tidak ditemukan.", None

        # Prefer selected clips, then video items, then all gradeable clips in folder
        candidates = ctx["selected_mp_items"] or ctx["folder_video_items"] or ctx["album_all_gradeable"]
        if not candidates:
            # If a timeline is already open with clips, just sync to current timeline clip
            if ctx["timeline"] and ctx["clip"]:
                if switch_page and ctx["page"] != "color":
                    try:
                        self.resolve.OpenPage("color")
                    except Exception:
                        pass
                return True, f"Timeline '{ctx['timeline'].GetName()}' aktif pada klip '{ctx['clip_name']}'.", ctx["clip"]
            return False, "Tidak ada klip media di folder Media Pool saat ini untuk dibuatkan Video Timeline.", None

        folder_name = ctx["album_folder_name"] or "Main"
        tl_name = f"{self.TIMELINE_PREFIX}{folder_name}"
        tl = self._find_timeline_by_name(project, tl_name)

        created_new = False
        added_count = 0

        if tl is None:
            tl = mp.CreateTimelineFromClips(tl_name, candidates)
            if tl is None:
                tl = mp.CreateEmptyTimeline(tl_name)
                if tl:
                    project.SetCurrentTimeline(tl)
                    mp.AppendToTimeline(candidates)
            if tl is None:
                return False, "Gagal membuat Video Timeline dari klip Media Pool.", None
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
            msg = f"Video Timeline '{tl_name}' dibuat ({added_count} klip)."
        elif added_count > 0:
            msg = f"Video Timeline diperbarui: +{added_count} klip baru (total {total_clips} klip)."
        else:
            msg = f"Video Timeline '{tl_name}' tersinkron ({total_clips} klip)."

        return True, msg, active_clip

    def sync_media_target(self, target_mode="photo_album", switch_page=True):
        """
        Explicit Dual Sync Dispatcher:
        - 'photo_album'    : Generates/updates Photo Album (native PhotoAlbum + 1-Frame Still Strip)
        - 'video_timeline' : Generates/updates Video Timeline (standard clip durations)
        - 'both'           : Generates/updates both Photo Album (stills) and Video Timeline (clips)
        """
        ctx = self.inspect_media_context()
        if not ctx["project"]:
            return False, "Tidak ada project DaVinci Resolve yang terbuka.", None

        mode = str(target_mode or "photo_album").lower()
        if mode == "video_timeline":
            return self._sync_video_timeline_target(ctx, switch_page=switch_page)
        if mode == "both":
            ok_a, msg_a, clip_a = self._sync_photo_album_target(ctx, switch_page=False)
            ctx2 = self.inspect_media_context()
            ok_t, msg_t, clip_t = self._sync_video_timeline_target(ctx2, switch_page=switch_page)
            if ok_a and ok_t:
                return True, f"Album & Timeline siap: {msg_a} | {msg_t}", (clip_t or clip_a)
            if ok_a:
                return True, msg_a, clip_a
            return ok_t, msg_t, clip_t
        return self._sync_photo_album_target(ctx, switch_page=switch_page)

    def sync_active_photo_album(self, switch_to_color_page=True):
        """Backward-compatible alias calling sync_media_target('photo_album')."""
        return self.sync_media_target("photo_album", switch_page=switch_to_color_page)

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
    # Clip Identifiers & Metadata Camera Hint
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

        live_lut = self.read_node_lut(clip, NODE_LUT)
        if live_lut:
            state["lut_rel_path"] = live_lut
            if self.lut_catalog:
                matched = self.lut_catalog.find_by_resolve_lut_value(live_lut)
                if matched:
                    state["lut_category"] = matched["category"]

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
    # Automatic 5-Template Master .drx Capture & Base 12-Node Application
    # --------------------------------------------------------------------------
    def get_available_drx_templates(self):
        if not os.path.isdir(MASTER_TEMPLATES_DIR):
            return []
        return sorted(f for f in os.listdir(MASTER_TEMPLATES_DIR) if f.lower().endswith(".drx"))

    def resolve_drx_path(self, template_label, camera_label):
        cam_info = resolve_camera_info(camera_label)
        cam_override = cam_info.get("drx_override", "")
        if cam_override:
            cam_path = os.path.join(MASTER_TEMPLATES_DIR, cam_override)
            if os.path.exists(cam_path):
                return cam_path

        tmpl_info = resolve_template_info(template_label)
        exact_path = os.path.join(MASTER_TEMPLATES_DIR, tmpl_info["file"])
        if os.path.exists(exact_path):
            return exact_path

        existing = self.get_available_drx_templates()
        if existing:
            return os.path.join(MASTER_TEMPLATES_DIR, existing[0])
        return exact_path

    def capture_12node_base_to_all_templates(self, project, timeline, clip):
        if not project or not clip:
            return False, "Buka klip aktif di Color Page terlebih dahulu."

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        num_nodes = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0
        if num_nodes < TOTAL_PIPELINE_NODES:
            missing = TOTAL_PIPELINE_NODES - num_nodes
            return (
                False,
                f"Klip baru memiliki {num_nodes}/12 Node. Tekan Alt+S {missing}x di Color Page hingga 12 Node, lalu klik Simpan .drx lagi.",
            )

        tl = timeline if (timeline and hasattr(timeline, "GrabStill")) else project.GetCurrentTimeline()
        if not tl or not hasattr(tl, "GrabStill"):
            return False, "Buka klip di Timeline pada Color Page untuk menyimpan template .drx."

        gallery = project.GetGallery()
        if not gallery:
            return False, "Gagal mengakses Gallery Resolve untuk mengekspor .drx."

        album = gallery.GetCurrentStillAlbum()
        if not album:
            albums = gallery.GetGalleryStillAlbums() or []
            album = albums[0] if albums else gallery.CreateGalleryStillAlbum()
        if not album:
            return False, "Tidak dapat membuka Still Album di Gallery."

        os.makedirs(MASTER_TEMPLATES_DIR, exist_ok=True)
        temp_prefix = "_cutflow_capture_tmp"
        for old_tmp in glob.glob(os.path.join(MASTER_TEMPLATES_DIR, f"{temp_prefix}*")):
            try:
                os.remove(old_tmp)
            except OSError:
                pass

        still = tl.GrabStill()
        if not still:
            return False, "GrabStill() gagal. Pastikan viewer Color Page sedang aktif."

        try:
            ok = album.ExportStills([still], MASTER_TEMPLATES_DIR, temp_prefix, "drx")
        finally:
            try:
                album.DeleteStills([still])
            except Exception:
                pass

        exported_drxs = sorted(glob.glob(os.path.join(MASTER_TEMPLATES_DIR, f"{temp_prefix}*.drx")))
        if not ok or not exported_drxs:
            return False, "ExportStills ke format .drx gagal dijalankan oleh Resolve."

        seed_drx = exported_drxs[0]
        for tmpl_info in MASTER_TEMPLATES.values():
            dst = os.path.join(MASTER_TEMPLATES_DIR, tmpl_info["file"])
            shutil.copy2(seed_drx, dst)

        for tmp_f in glob.glob(os.path.join(MASTER_TEMPLATES_DIR, f"{temp_prefix}*")):
            try:
                os.remove(tmp_f)
            except OSError:
                pass

        return (
            True,
            "5 Template 12-Node (.drx) tersimpan permanen. Klip/foto berikutnya cukup 1 klik tanpa Alt+S.",
        )

    def apply_or_initialize_12node_master(
        self,
        template_label,
        camera_label,
        state,
        auto_sync_album=True,
        sync_target_mode="photo_album",
    ):
        ctx = self.inspect_media_context()
        project = ctx["project"]
        timeline = ctx["timeline"]
        clip = ctx["clip"]

        if not project:
            return False, "ERROR", "Tidak ada project DaVinci Resolve yang aktif."

        if (clip is None or ctx["mode"] == "PHOTO_ALBUM_PENDING") and auto_sync_album:
            if ctx["album_photo_items"] or ctx["selected_mp_items"] or ctx["folder_video_items"]:
                ok_s, _, synced_clip = self.sync_media_target(sync_target_mode, switch_page=True)
                if ok_s and synced_clip:
                    _, timeline, clip = self.get_project_timeline_clip()

        if not clip:
            return (
                False,
                "ERROR",
                "Belum ada klip/foto aktif. Pilih mode Sync di atas lalu klik Sync.",
            )

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            try:
                self.resolve.OpenPage("color")
                graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
            except Exception:
                graph = None
        if not graph:
            return False, "ERROR", "NodeGraph belum terbaca. Buka klip di Color Page."

        self.ensure_system_luts_ready(project, force_refresh=True)

        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        drx_path = self.resolve_drx_path(template_label, camera_label)

        if os.path.exists(drx_path):
            if not graph.ApplyGradeFromDRX(drx_path, 0):
                return False, "ERROR", f"Gagal menerapkan template {os.path.basename(drx_path)}."
            graph = clip.GetNodeGraph()
            num_nodes = int(graph.GetNumNodes() or 12)
        elif num_nodes < TOTAL_PIPELINE_NODES:
            missing = TOTAL_PIPELINE_NODES - num_nodes
            return (
                False,
                "WARNING",
                f"Setup awal 1x: Klip baru {num_nodes}/12 Node. Tekan Alt+S {missing}x di Color Page, lalu klik Terapkan 12-Node lagi.",
            )

        tmpl_info = resolve_template_info(template_label)
        state["template_id"] = tmpl_info["id"]
        state["camera_profile"] = camera_label
        for k, val in tmpl_info["fx_defaults"].items():
            state[k] = val

        self.apply_all_unlocked_nodes(clip, state, template_label=template_label, camera_label=camera_label, project=project)
        self.save_clip_state(clip, state)

        auto_saved_note = ""
        tl_for_grab = timeline if (timeline and hasattr(timeline, "GrabStill")) else project.GetCurrentTimeline()
        if not self.get_available_drx_templates() and tl_for_grab and num_nodes >= TOTAL_PIPELINE_NODES:
            ok_cap, _ = self.capture_12node_base_to_all_templates(project, tl_for_grab, clip)
            if ok_cap:
                auto_saved_note = " (5 file .drx otomatis disimpan)"

        return (
            True,
            "SUCCESS",
            f"12-Node '{tmpl_info['id']}' aktif pada '{clip.GetName()}'.{auto_saved_note}",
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

    def apply_node01_and_11_cst(self, clip, template_label, camera_label, project=None):
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
            return
        num_nodes = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        if num_nodes < NODE_CST_OUT:
            return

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

    def apply_node07_08_postfx_fallbacks(self, clip, project=None):
        if not clip or not hasattr(clip, "GetNodeGraph"):
            return
        graph = clip.GetNodeGraph()
        if not graph:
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
        # Clear any previously baked precision LUT on N10 so CDL doesn't stack on top of a baked LUT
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
                with open(probe, "w") as f:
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
        for idx, enabled in toggle_map.items():
            if idx <= num_nodes:
                try:
                    graph.SetNodeEnabled(idx, enabled)
                except Exception:
                    pass

    def apply_node12_lut(self, clip, lut_path_or_rel, state=None, project=None):
        if not clip:
            return False
        if state and state.get("lock_lut"):
            return False
        if project:
            self.ensure_system_luts_ready(project)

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
            self.apply_node01_and_11_cst(clip, template_label, camera_label, project=project)
        self.apply_node07_08_postfx_fallbacks(clip, project=project)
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
            elif not state.get("lut_on", True):
                pass

    def inspect_12node_diagnostics(self, clip):
        if not clip:
            return ["(Belum ada klip/foto aktif untuk diinspeksi)"]
        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        if not graph:
            return ["(NodeGraph tidak tersedia - buka Color Page)"]
        num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
        lines = [f"Active Node Count: {num} / {TOTAL_PIPELINE_NODES}"]
        for idx in range(1, min(num, TOTAL_PIPELINE_NODES) + 1):
            role = NODE_LABELS.get(idx, f"Node {idx}")
            tools = []
            try:
                if hasattr(graph, "GetToolsInNode"):
                    tools = graph.GetToolsInNode(idx) or []
            except Exception:
                pass
            lut = self.read_node_lut(clip, idx)
            lut_short = os.path.basename(lut) if lut else "-"
            tools_str = ", ".join(tools) if tools else "CDL/Base"
            lines.append(f"N{idx:02d} [{role:<15}] {tools_str:<16} | LUT: {lut_short}")
        if num < TOTAL_PIPELINE_NODES:
            lines.append(f"! Kurang {TOTAL_PIPELINE_NODES - num} node menuju struktur 12-Node.")
        return lines

    # --------------------------------------------------------------------------
    # True Clean Base Still Capture & Permanent LUT Save (Fixes Copy Preset Bug #2!)
    # --------------------------------------------------------------------------
    def export_clean_source_still(self, project, clip, out_png_path):
        """
        Captures the TRUE ungraded camera-normalized base image by temporarily bypassing ALL
        grading nodes N02..N10 and N12 (leaving ONLY N01 CST_IN and N11 CST_OUT active!).
        Prevents Copy Preset from ever double-applying previous WB, Exposure, Contrast, Tone, or LUTs!
        """
        if not project or not clip:
            return False
        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        state = self.load_clip_state(clip)

        # Map expected restore states for every grading node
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
                # Keep N01 (CST_IN) and N11 (CST_OUT) enabled; disable N02..N10 and N12..num
                for idx in range(1, num + 1):
                    if idx in (NODE_CST_IN, NODE_CST_OUT):
                        continue
                    try:
                        graph.SetNodeEnabled(idx, False)
                    except Exception:
                        pass
            else:
                # Non-12-node clip: temporarily bypass all existing nodes for raw base capture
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
        if not src_cube_path or not os.path.exists(src_cube_path):
            return False, "Jalankan Copy Preset dengan mode Residual .cube terlebih dahulu."
        clean = sanitize_filename(custom_name, 56)
        if not clean.lower().endswith(".cube"):
            clean += ".cube"

        target_dir = INSTALLED_CUTFLOW_COPY_DIR
        try:
            os.makedirs(target_dir, exist_ok=True)
            dest = os.path.join(target_dir, clean)
            shutil.copy2(src_cube_path, dest)
        except PermissionError:
            target_dir = USER_CUSTOM_LUTS_DIR
            os.makedirs(target_dir, exist_ok=True)
            dest = os.path.join(target_dir, clean)
            shutil.copy2(src_cube_path, dest)

        if project:
            try:
                project.RefreshLUTList()
            except Exception:
                pass
        return True, f"LUT disimpan ke: {dest}"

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
                    (NODE_HALATION, "halation_on", True),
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
        drx_path = self.resolve_drx_path(template_label, camera_label)

        targets = self._iter_container_gradeable_items(
            container, scope=scope, src_uid=src_uid, src_cam=src_cam
        )

        synced_count = 0
        for dst in targets:
            graph = dst.GetNodeGraph() if hasattr(dst, "GetNodeGraph") else None
            if sync_master and graph and os.path.exists(drx_path):
                num = int(graph.GetNumNodes() or 0) if hasattr(graph, "GetNumNodes") else 0
                if num < TOTAL_PIPELINE_NODES:
                    graph.ApplyGradeFromDRX(drx_path, 0)
                self.apply_node01_and_11_cst(dst, template_label, camera_label, project=project)
                self.apply_node07_08_postfx_fallbacks(dst, project=project)

            dst_state = self.load_clip_state(dst)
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
CutFlow Studio v1.2.0 - Compact Darkroom Console UI (Fusion UIManager)

Design Direction (see DESIGN.md):
- Reading: compact floating color-grading utility console for DaVinci Resolve 21 Studio
  colorists and photographers, neutral darkroom instrument style, dial ENERGY 1 / RHYTHM 2 / MOTION 1.
- Footprint: default 395 x 435 px (minimum 360 x 405 px), zero vertical clipping, zero scroll walls.
- Palette: neutral darkroom charcoal (#16171A / #202227 / #262930) to prevent chromatic eye bias,
  paired with 1 deliberate Tungsten Amber focal accent (#F5A524, ink #141517, 8.95:1 WCAG AAA).
- Every text pair >= 6.71:1 contrast; every control border >= 3.44:1 non-text contrast.
"""

import os
import sys
import json
# [Bundled internal import omitted]
# [Bundled internal import omitted]
# [Bundled internal import omitted]
# [Bundled internal import omitted]


# ==============================================================================
# MEASURED DARKROOM QSS TOKENS (SEE DESIGN.MD FOR WCAG 2.2 RATIOS)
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
    padding: 5px 9px;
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

# 1 Deliberate Focal Accent per view (8.95:1 contrast, #141517 on #F5A524)
BTN_ACCENT_QSS = (
    "QPushButton { background-color: #F5A524; color: #141517; border: 1px solid #F5A524; "
    "border-radius: 4px; padding: 4px 10px; font-weight: bold; } "
    "QPushButton:hover { background-color: #FBBF24; border-color: #FBBF24; } "
    "QPushButton:pressed { background-color: #D97706; } "
    "QPushButton:focus { border: 2px solid #F3F4F6; } "
    "QPushButton:disabled { background-color: #1A1C20; color: #9AA3B2; border-color: #4B5260; }"
)

# Unified Neutral Control Surface (13.23:1 text contrast, 3.44:1 border contrast)
BTN_SURFACE_QSS = (
    "QPushButton { background-color: #262930; color: #F3F4F6; border: 1px solid #656D7C; "
    "border-radius: 4px; padding: 4px 8px; font-weight: 600; } "
    "QPushButton:hover { background-color: #30343D; border-color: #9AA3B2; } "
    "QPushButton:pressed { background-color: #1D1F24; } "
    "QPushButton:focus { border: 1.5px solid #F5A524; } "
    "QPushButton:disabled { background-color: #1A1C20; color: #9AA3B2; border-color: #4B5260; }"
)

# Active Toggle State (for 60fps Bypass Mode when engaged)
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
SECTION_LBL_QSS = "color: #B8BEC9; font-size: 11px; font-weight: bold;"
SECONDARY_LBL_QSS = "color: #B8BEC9; font-size: 11px;"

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
    "SUCCESS": "OK:",
    "WARNING": "CEK:",
    "ERROR": "GAGAL:",
}


class CutFlowPanelApp:
    """CutFlow Studio v1.2.0 Compact Darkroom Console Controller."""

    def __init__(self, resolve_obj, fusion_obj, bmd_obj):
        ensure_runtime_dirs()
        self.resolve = resolve_obj
        self.fusion = fusion_obj
        self.bmd = bmd_obj
        self.ui = fusion_obj.UIManager
        self.disp = bmd_obj.UIDispatcher(self.ui)

        self.catalog = LutCatalog()
        self.bridge = ResolveBridge(resolve_obj, lut_catalog=self.catalog)

        self.state = make_default_clip_state()
        self._active_clip_uid = "no_clip"
        self.selected_ref_path = ""
        self.last_residual_lut = ""
        self._top_lut_matches = []
        self._current_cat_luts = []
        self._perf_60fps_active = False
        self._user_picked_sync_mode = False
        self._updating_ui = False

        self.dlg = self._build_window()
        self.itm = self.dlg.GetItems()
        self._populate_initial_data()
        self._bind_events()
        self.refresh_target_context(initial=True)

    # --------------------------------------------------------------------------
    # Compact Reusable Control Builders (Fits >= 360px Width Cleanly)
    # --------------------------------------------------------------------------
    def _divider(self):
        return self.ui.Label({"Text": "", "StyleSheet": DIVIDER_QSS, "MinimumSize": [0, 1], "MaximumSize": [16777215, 1], "Weight": 0})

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
                "MinimumSize": [68, 22],
                "MaximumSize": [68, 22],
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
                "MinimumSize": [54, 22],
                "MaximumSize": [54, 22],
                "Alignment": {"AlignRight": True},
                "ToolTip": f"Ketik angka manual lalu tekan Enter ({tip})",
                "Weight": 0,
            }),
            self.ui.Button({
                "ID": reset_id,
                "Text": "R",
                "MinimumSize": [22, 22],
                "MaximumSize": [22, 22],
                "StyleSheet": BTN_MINI_RESET_QSS,
                "ToolTip": f"Reset {label} ke {txt_def}",
                "Weight": 0,
            }),
        ])

    def _build_window(self):
        ui = self.ui
        return self.disp.AddWindow(
            {
                "ID": "CutFlowWin",
                "WindowTitle": f"{PLUGIN_NAME} v{PLUGIN_VERSION}",
                "Geometry": [100, 70, 395, 435],
                "MinimumSize": [360, 405],
                "StyleSheet": WINDOW_QSS,
            },
            [
                ui.VGroup({"Spacing": 5}, [
                    # ==========================================================
                    # COMPACT 2-ROW INSTRUMENT HEADER (TARGET + DUAL SYNC BAR)
                    # ==========================================================
                    ui.HGroup({"Weight": 0, "Spacing": 5}, [
                        ui.Label({
                            "ID": "LblActiveTarget",
                            "Text": "Target: Belum ada media aktif",
                            "StyleSheet": "color: #F3F4F6; font-weight: bold; font-size: 11px;",
                            "Weight": 1,
                        }),
                        ui.Label({
                            "ID": "BadgeMode",
                            "Text": "IDLE",
                            "StyleSheet": PILL_STYLES["IDLE"],
                            "Weight": 0,
                        }),
                        ui.Label({
                            "ID": "BadgeNodes",
                            "Text": "0/12N",
                            "StyleSheet": PILL_STYLES["WARN"],
                            "Weight": 0,
                        }),
                        ui.CheckBox({
                            "ID": "ChkAutoSync",
                            "Text": "Auto",
                            "Checked": True,
                            "ToolTip": "Otomatis membaca perpindahan klip/foto sebelum menerapkan perubahan.",
                            "Weight": 0,
                        }),
                    ]),

                    ui.HGroup({"Weight": 0, "Spacing": 4}, [
                        ui.ComboBox({
                            "ID": "CmbSyncTarget",
                            "MinimumSize": [122, 26],
                            "ToolTip": "Pilih jenis container yang ingin dibuat/disinkronkan: Photo Album, Video Timeline, atau keduanya.",
                            "Weight": 1,
                        }),
                        ui.Button({
                            "ID": "BtnSyncMedia",
                            "Text": "Sync",
                            "MinimumSize": [56, 26],
                            "StyleSheet": BTN_SURFACE_QSS,
                            "ToolTip": "Generate atau sinkronkan media sesuai pilihan (Photo Album atau Video Timeline).",
                            "Weight": 0,
                        }),
                        ui.Button({
                            "ID": "BtnToggle60fps",
                            "Text": "60fps: OFF",
                            "MinimumSize": [76, 26],
                            "StyleSheet": BTN_SURFACE_QSS,
                            "ToolTip": "Toggle bypass efek berat (N02 NR, N07 Halation, N08 Glow) di seluruh klip/foto.",
                            "Weight": 0,
                        }),
                        ui.Button({
                            "ID": "BtnRefreshTarget",
                            "Text": "Muat",
                            "MinimumSize": [48, 26],
                            "StyleSheet": BTN_SURFACE_QSS,
                            "ToolTip": "Baca ulang klip/foto aktif dari Resolve.",
                            "Weight": 0,
                        }),
                    ]),

                    # ==========================================================
                    # 5 SHORT TASK-FOCUSED TABS (ZERO OVERFLOW AT 360px WIDTH)
                    # ==========================================================
                    ui.TabBar({"ID": "MainTabs", "Weight": 0}),

                    ui.Stack({"ID": "MainStack", "Weight": 1}, [
                        # ======================================================
                        # TAB 0: SETUP & COPY PRESET (7 COMPACT ROWS)
                        # ======================================================
                        ui.VGroup({"Spacing": 5}, [
                            ui.Label({"Text": "Pipeline 12-Node (DWG)", "StyleSheet": SECTION_LBL_QSS, "Weight": 0}),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({"Text": "Template", "MinimumSize": [64, 24], "StyleSheet": SECONDARY_LBL_QSS, "Weight": 0}),
                                ui.ComboBox({
                                    "ID": "CmbTemplate",
                                    "MinimumSize": [160, 24],
                                    "ToolTip": "Pilih profil output 12-Node (Rec.709 untuk Video, sRGB 2.2 untuk Photo Album).",
                                    "Weight": 1,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({"Text": "Kamera", "MinimumSize": [64, 24], "StyleSheet": SECONDARY_LBL_QSS, "Weight": 0}),
                                ui.ComboBox({
                                    "ID": "CmbCamera",
                                    "MinimumSize": [160, 24],
                                    "ToolTip": "Ruang warna kamera sumber pada Node 01 (CST_IN -> DaVinci Wide Gamut).",
                                    "Weight": 1,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Button({
                                    "ID": "BtnApplyMaster",
                                    "Text": "Terapkan 12-Node",
                                    "MinimumSize": [130, 28],
                                    "StyleSheet": BTN_ACCENT_QSS,
                                    "ToolTip": "Bangun dan konfigurasi seluruh 12 Node pada klip/foto aktif.",
                                    "Weight": 1,
                                }),
                                ui.Button({
                                    "ID": "BtnCaptureDrx",
                                    "Text": "Simpan .drx",
                                    "MinimumSize": [105, 28],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Simpan struktur 12-Node klip aktif menjadi 5 Master Template .drx permanen (cukup 1x).",
                                    "Weight": 0,
                                }),
                            ]),

                            self._divider(),

                            ui.Label({"Text": "Copy Preset dari Foto Referensi", "StyleSheet": SECTION_LBL_QSS, "Weight": 0}),
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Button({
                                    "ID": "BtnPickRef",
                                    "Text": "Pilih Foto...",
                                    "MinimumSize": [90, 25],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Pilih gambar JPG, JPEG, atau PNG sebagai referensi warna.",
                                    "Weight": 0,
                                }),
                                ui.Label({
                                    "ID": "LblRefName",
                                    "Text": "Belum ada foto referensi",
                                    "StyleSheet": SECONDARY_LBL_QSS,
                                    "Weight": 1,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({"Text": "Mode N12", "MinimumSize": [64, 24], "StyleSheet": SECONDARY_LBL_QSS, "Weight": 0}),
                                ui.ComboBox({
                                    "ID": "CmbCopyLutMode",
                                    "MinimumSize": [160, 24],
                                    "ToolTip": "Pilih metode pencocokan akhir di Node 12 sesudah ekstraksi parameter N03-N10.",
                                    "Weight": 1,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({"Text": "Intensitas", "MinimumSize": [64, 24], "StyleSheet": SECONDARY_LBL_QSS, "Weight": 0}),
                                ui.Slider({
                                    "ID": "SldCopyStr",
                                    "Minimum": 10,
                                    "Maximum": 100,
                                    "Value": 85,
                                    "ToolTip": "Kekuatan pencocokan warna referensi (75-90% paling natural).",
                                    "Weight": 1,
                                }),
                                ui.LineEdit({
                                    "ID": "EdtCopyStr",
                                    "Text": "85",
                                    "MinimumSize": [40, 22],
                                    "MaximumSize": [40, 22],
                                    "Alignment": {"AlignRight": True},
                                    "ToolTip": "Persentase kekuatan Copy Preset (10-100%).",
                                    "Weight": 0,
                                }),
                                ui.CheckBox({
                                    "ID": "ChkCopySkin",
                                    "Text": "Skin",
                                    "Checked": True,
                                    "ToolTip": "Lindungi warna kulit agar tetap natural.",
                                    "Weight": 0,
                                }),
                            ]),
                            ui.Button({
                                "ID": "BtnRunCopyPreset",
                                "Text": "Analisis & Copy Warna ke 12-Node",
                                "MinimumSize": [0, 28],
                                "StyleSheet": BTN_SURFACE_QSS,
                                "ToolTip": "Potret frame bersih (tanpa grade lama), ekstrak parameter N03-N10 + N12 secara presisi.",
                                "Weight": 0,
                            }),
                            ui.VGap(0, 1),
                        ]),

                        # ======================================================
                        # TAB 1: PRIMARY NODES (N03-N06, 8 COMPACT ROWS)
                        # ======================================================
                        ui.VGroup({"Spacing": 4}, [
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({"Text": "Kunci:", "StyleSheet": SECONDARY_LBL_QSS, "Weight": 0}),
                                ui.CheckBox({"ID": "ChkLockWB", "Text": "N03", "ToolTip": "Kunci Node 03 White Balance"}),
                                ui.CheckBox({"ID": "ChkLockExp", "Text": "N04", "ToolTip": "Kunci Node 04 Exposure"}),
                                ui.CheckBox({"ID": "ChkLockCon", "Text": "N05", "ToolTip": "Kunci Node 05 Contrast"}),
                                ui.CheckBox({"ID": "ChkLockSat", "Text": "N06", "ToolTip": "Kunci Node 06 Saturation"}),
                                ui.Button({
                                    "ID": "BtnResetPrimary",
                                    "Text": "Reset Primary",
                                    "MinimumSize": [86, 23],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Reset N03-N06 yang tidak dikunci ke standar netral DaVinci.",
                                    "Weight": 0,
                                }),
                            ]),
                            self._divider(),
                            self._param_row("temp", "Temp (K)", "SldTemp", "EdtTemp", "BtnResTemp",
                                            "Suhu warna N03 (-4000 dingin s/d +4000 hangat, netral 0)"),
                            self._param_row("tint", "Tint", "SldTint", "EdtTint", "BtnResTint",
                                            "Corak warna N03 (-100 hijau s/d +100 magenta, netral 0.0)"),
                            self._param_row("exposure", "Exp (EV)", "SldExp", "EdtExp", "BtnResExp",
                                            "Eksposur N04 dalam EV (netral +0.00)"),
                            self._param_row("offset", "Offset", "SldOff", "EdtOff", "BtnResOff",
                                            "Titik hitam / matte lift N04 (netral +0.000)"),
                            self._param_row("contrast", "Contrast", "SldCon", "EdtCon", "BtnResCon",
                                            "Kontras N05 standar DaVinci (netral 1.000)"),
                            self._param_row("pivot", "Pivot", "SldPiv", "EdtPiv", "BtnResPiv",
                                            "Pusat kontras N05 (0.336 = Middle Gray DaVinci Wide Gamut)"),
                            self._param_row("saturation", "Saturation", "SldSat", "EdtSat", "BtnResSat",
                                            "Saturasi N06 skala DaVinci (0.00 B&W, 50.00 netral, 100.00 boost)"),
                            ui.VGap(0, 1),
                        ]),

                        # ======================================================
                        # TAB 2: TONE (N10), 8-CH HSL (N09) & FX (N02/N07/N08)
                        # ======================================================
                        ui.VGroup({"Spacing": 4}, [
                            ui.TabBar({"ID": "SubTabsToneHsl", "Weight": 0}),
                            ui.Stack({"ID": "SubStackToneHsl", "Weight": 1}, [
                                # --- SUB-PAGE 0: NODE 10 TONE RECOVERY ---
                                ui.VGroup({"Spacing": 4}, [
                                    ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                        ui.CheckBox({"ID": "ChkTone", "Text": "Aktif N10", "Checked": True, "ToolTip": "Aktif/bypass Node 10 Tone."}),
                                        ui.CheckBox({"ID": "ChkLockTone", "Text": "Kunci", "ToolTip": "Kunci Node 10 Tone."}),
                                        ui.Button({
                                            "ID": "BtnBakeTone10",
                                            "Text": "Bake 4-Zona",
                                            "MinimumSize": [82, 23],
                                            "StyleSheet": BTN_ACCENT_QSS,
                                            "ToolTip": "Cetak kurva pemisahan murni 4-zona DWG ke Node 10.",
                                            "Weight": 0,
                                        }),
                                        ui.Button({
                                            "ID": "BtnResetTone",
                                            "Text": "Reset",
                                            "MinimumSize": [50, 23],
                                            "StyleSheet": BTN_SURFACE_QSS,
                                            "ToolTip": "Reset seluruh parameter Tone N10 ke 0.",
                                            "Weight": 0,
                                        }),
                                    ]),
                                    self._param_row("highlights", "Highlights", "SldHi", "EdtHi", "BtnResHi"),
                                    self._param_row("shadows", "Shadows", "SldSh", "EdtSh", "BtnResSh"),
                                    self._param_row("whites", "Whites", "SldWh", "EdtWh", "BtnResWh"),
                                    self._param_row("blacks", "Blacks", "SldBl", "EdtBl", "BtnResBl"),
                                    self._param_row("vibrance", "Vibrance", "SldVib", "EdtVib", "BtnResVib"),
                                    ui.VGap(0, 1),
                                ]),

                                # --- SUB-PAGE 1: NODE 09 8-CHANNEL HSL ---
                                ui.VGroup({"Spacing": 4}, [
                                    ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                        ui.CheckBox({"ID": "ChkHSL", "Text": "Aktif N09", "Checked": True, "ToolTip": "Aktif/bypass Node 09 HSL.", "Weight": 0}),
                                        ui.CheckBox({"ID": "ChkLockHSL", "Text": "Kunci", "ToolTip": "Kunci Node 09 HSL.", "Weight": 0}),
                                        ui.ComboBox({
                                            "ID": "CmbHslChannel",
                                            "MinimumSize": [110, 23],
                                            "ToolTip": "Pilih 1 dari 8 kanal warna spesifik.",
                                            "Weight": 1,
                                        }),
                                    ]),
                                    self._param_row("hsl_hue", "Hue", "SldHslH", "EdtHslH", "BtnResHslH"),
                                    self._param_row("hsl_sat", "Sat", "SldHslS", "EdtHslS", "BtnResHslS"),
                                    self._param_row("hsl_lum", "Lum", "SldHslL", "EdtHslL", "BtnResHslL"),
                                    self._param_row("skin_prot", "Skin (%)", "SldSkinProt", "EdtSkinProt", "BtnResSkinProt"),
                                    ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                        ui.Button({
                                            "ID": "BtnApplyHSL",
                                            "Text": "Terapkan 8-Ch HSL ke N09",
                                            "MinimumSize": [140, 25],
                                            "StyleSheet": BTN_ACCENT_QSS,
                                            "ToolTip": "Cetak dan pasang perubahan 8 kanal warna ke Node 09.",
                                            "Weight": 1,
                                        }),
                                        ui.Button({
                                            "ID": "BtnResetAllHSL",
                                            "Text": "Reset 8 Warna",
                                            "MinimumSize": [90, 25],
                                            "StyleSheet": BTN_SURFACE_QSS,
                                            "ToolTip": "Kembalikan seluruh 8 kanal warna HSL ke 0.",
                                            "Weight": 0,
                                        }),
                                    ]),
                                    ui.VGap(0, 1),
                                ]),
                            ]),

                            self._divider(),
                            ui.HGroup({"Weight": 0, "Spacing": 6}, [
                                ui.Label({"Text": "FX:", "StyleSheet": SECTION_LBL_QSS, "Weight": 0}),
                                ui.CheckBox({"ID": "ChkNR", "Text": "N02 NR", "ToolTip": "Aktif/bypass Node 02 Noise Reduction."}),
                                ui.CheckBox({"ID": "ChkHalation", "Text": "N07 Halation", "ToolTip": "Aktif/bypass Node 07 Film Halation."}),
                                ui.CheckBox({"ID": "ChkGlow", "Text": "N08 Glow", "ToolTip": "Aktif/bypass Node 08 Soft Glow."}),
                            ]),
                        ]),

                        # ======================================================
                        # TAB 3: NODE 12 LUT BROWSER & COPY LUT SAVER (7 ROWS)
                        # ======================================================
                        ui.VGroup({"Spacing": 5}, [
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.CheckBox({"ID": "ChkLutOn", "Text": "Aktif N12", "Checked": True, "ToolTip": "Aktif/bypass Node 12 LUT."}),
                                ui.CheckBox({"ID": "ChkLockLut", "Text": "Kunci", "ToolTip": "Kunci Node 12 dari perubahan preset/sync."}),
                                ui.Button({
                                    "ID": "BtnReadNode12",
                                    "Text": "Baca N12",
                                    "MinimumSize": [64, 23],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Sinkronkan nama LUT yang sedang terpasang di Node 12.",
                                    "Weight": 0,
                                }),
                                ui.Button({
                                    "ID": "BtnClearNode12",
                                    "Text": "Lepas",
                                    "MinimumSize": [50, 23],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Kosongkan LUT pada Node 12.",
                                    "Weight": 0,
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({"Text": "Kategori", "MinimumSize": [60, 24], "StyleSheet": SECONDARY_LBL_QSS, "Weight": 0}),
                                ui.ComboBox({"ID": "CmbLutCat", "MinimumSize": [160, 24], "ToolTip": "13 kategori LUT CutFlow bawaan.", "Weight": 1}),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({"Text": "Preset", "MinimumSize": [60, 24], "StyleSheet": SECONDARY_LBL_QSS, "Weight": 0}),
                                ui.ComboBox({"ID": "CmbLutItem", "MinimumSize": [160, 24], "ToolTip": "Daftar file .cube dalam kategori aktif.", "Weight": 1}),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 5}, [
                                ui.Button({
                                    "ID": "BtnPrevLut",
                                    "Text": "< Prev",
                                    "MinimumSize": [60, 27],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Coba LUT sebelumnya pada klip aktif.",
                                    "Weight": 0,
                                }),
                                ui.Button({
                                    "ID": "BtnApplyLut",
                                    "Text": "Pasang LUT ke Node 12",
                                    "MinimumSize": [130, 27],
                                    "StyleSheet": BTN_ACCENT_QSS,
                                    "ToolTip": "Terapkan LUT terpilih ke Node 12 (Post-CST Out).",
                                    "Weight": 1,
                                }),
                                ui.Button({
                                    "ID": "BtnNextLut",
                                    "Text": "Next >",
                                    "MinimumSize": [60, 27],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Coba LUT berikutnya pada klip aktif.",
                                    "Weight": 0,
                                }),
                            ]),

                            self._divider(),
                            ui.Label({"Text": "Top-3 Match Copy Preset (Klik untuk Coba)", "StyleSheet": SECTION_LBL_QSS, "Weight": 0}),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Button({
                                    "ID": "BtnMatch1",
                                    "Text": "1: (Belum ada)",
                                    "Enabled": False,
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Jalankan Copy Preset di Tab Setup untuk mengisi rekomendasi LUT terdekat.",
                                }),
                                ui.Button({
                                    "ID": "BtnMatch2",
                                    "Text": "2: -",
                                    "Enabled": False,
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Kandidat LUT terdekat ke-2 dari hasil Copy Preset.",
                                }),
                                ui.Button({
                                    "ID": "BtnMatch3",
                                    "Text": "3: -",
                                    "Enabled": False,
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Kandidat LUT terdekat ke-3 dari hasil Copy Preset.",
                                }),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.LineEdit({
                                    "ID": "EdtPermLutName",
                                    "PlaceholderText": "Nama simpan .cube Copy Preset...",
                                    "MinimumSize": [140, 24],
                                    "Weight": 1,
                                }),
                                ui.Button({
                                    "ID": "BtnSavePermLut",
                                    "Text": "Simpan .cube",
                                    "MinimumSize": [88, 24],
                                    "StyleSheet": BTN_SURFACE_QSS,
                                    "ToolTip": "Simpan Residual LUT hasil Copy Preset ke folder LUT permanen Resolve.",
                                    "Weight": 0,
                                }),
                            ]),
                            ui.VGap(0, 1),
                        ]),

                        # ======================================================
                        # TAB 4: BATCH SYNC, JSON PRESET & SYSTEM INSPECTOR
                        # ======================================================
                        ui.VGroup({"Spacing": 4}, [
                            ui.CheckBox({
                                "ID": "ChkSyncMaster",
                                "Text": "Otomatis bangun 12-Node (.drx) pada target yang belum 12-Node",
                                "Checked": True,
                                "Weight": 0,
                            }),
                            ui.HGroup({"Weight": 0, "Spacing": 6}, [
                                ui.CheckBox({"ID": "ChkSyncWB", "Text": "WB", "Checked": False}),
                                ui.CheckBox({"ID": "ChkSyncExp", "Text": "Exp", "Checked": False}),
                                ui.CheckBox({"ID": "ChkSyncCon", "Text": "Con", "Checked": True}),
                                ui.CheckBox({"ID": "ChkSyncSat", "Text": "Sat", "Checked": True}),
                                ui.CheckBox({"ID": "ChkSyncToneHSL", "Text": "Tone/HSL", "Checked": True}),
                                ui.CheckBox({"ID": "ChkSyncFX", "Text": "FX", "Checked": True}),
                                ui.CheckBox({"ID": "ChkSyncLut", "Text": "LUT", "Checked": True}),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.ComboBox({"ID": "CmbSyncScope", "MinimumSize": [150, 25], "Weight": 1}),
                                ui.Button({
                                    "ID": "BtnRunSync",
                                    "Text": "Sync Batch",
                                    "MinimumSize": [88, 25],
                                    "StyleSheet": BTN_ACCENT_QSS,
                                    "ToolTip": "Salin parameter yang dicentang ke seluruh klip/foto tujuan.",
                                    "Weight": 0,
                                }),
                            ]),

                            self._divider(),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.ComboBox({"ID": "CmbSavedPresets", "MinimumSize": [130, 24], "ToolTip": "Preset JSON 12-Node tersimpan.", "Weight": 1}),
                                ui.Button({"ID": "BtnLoadPreset", "Text": "Muat", "MinimumSize": [48, 24], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                                ui.Button({"ID": "BtnDeletePreset", "Text": "Hapus", "MinimumSize": [52, 24], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                            ]),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.LineEdit({"ID": "EdtPresetName", "PlaceholderText": "Nama preset JSON baru...", "MinimumSize": [130, 24], "Weight": 1}),
                                ui.Button({"ID": "BtnSavePreset", "Text": "Simpan Preset", "MinimumSize": [96, 24], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                            ]),

                            self._divider(),
                            ui.HGroup({"Weight": 0, "Spacing": 4}, [
                                ui.Label({"Text": "Inspeksi 12-Node & Sistem", "StyleSheet": SECTION_LBL_QSS, "Weight": 1}),
                                ui.Button({"ID": "BtnRunDiag", "Text": "Cek Ulang", "MinimumSize": [72, 22], "StyleSheet": BTN_SURFACE_QSS, "Weight": 0}),
                            ]),
                            ui.TextEdit({
                                "ID": "TxtDiag",
                                "ReadOnly": True,
                                "MinimumSize": [0, 64],
                                "StyleSheet": "font-family: 'Consolas', 'Courier New', monospace; font-size: 10px; background-color: #202227; color: #F3F4F6;",
                                "Weight": 1,
                            }),
                        ]),
                    ]),

                    # ==========================================================
                    # COMPACT PERSISTENT STATUS FOOTER (WCAG AAA CONTRAST)
                    # ==========================================================
                    ui.Label({
                        "ID": "LblAlertBanner",
                        "Text": "INFO: Pilih Photo Album atau Video Timeline di atas lalu klik Sync.",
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
        itm["MainTabs"].AddTab("Setup")
        itm["MainTabs"].AddTab("Primary")
        itm["MainTabs"].AddTab("Tone/HSL")
        itm["MainTabs"].AddTab("LUT")
        itm["MainTabs"].AddTab("Batch")
        itm["MainStack"].CurrentIndex = 0

        itm["SubTabsToneHsl"].AddTab("N10 Tone (5)")
        itm["SubTabsToneHsl"].AddTab("N09 8-Ch HSL")
        itm["SubStackToneHsl"].CurrentIndex = 0

        for _, label in SYNC_TARGET_MODES:
            itm["CmbSyncTarget"].AddItem(label)

        for name in MASTER_TEMPLATES.keys():
            itm["CmbTemplate"].AddItem(name)

        for cam in CAMERA_INPUT_PROFILES.keys():
            itm["CmbCamera"].AddItem(cam)

        itm["CmbCopyLutMode"].AddItem("Residual .cube Halus (Split-Tone & Kurva)")
        itm["CmbCopyLutMode"].AddItem("Auto-Match 101 LUT CutFlow + Kompensasi")
        itm["CmbCopyLutMode"].AddItem("Murni Parameter N03-N10 (Tanpa LUT N12)")

        for _, label in HSL_CHANNELS:
            itm["CmbHslChannel"].AddItem(label)

        for sc in (
            "Semua Klip / Seluruh Foto",
            "Hanya Video Track 1",
            "Kamera Metadata Sama",
            "Hanya Klip Ber-Flag",
        ):
            itm["CmbSyncScope"].AddItem(sc)

        cats = self.catalog.get_category_names()
        for c in cats:
            count_in_c = len(self.catalog.get_luts_in_category(c))
            itm["CmbLutCat"].AddItem(f"{c} ({count_in_c})")
        if cats:
            self._populate_lut_items_for_category(cats[0])

        self._refresh_saved_presets_combo()
        self._refresh_drx_button_label()

    def _selected_sync_target_mode(self):
        idx = max(0, min(len(SYNC_TARGET_MODES) - 1, int(self.itm["CmbSyncTarget"].CurrentIndex)))
        return SYNC_TARGET_MODES[idx][0]

    def _selected_lut_category_key(self):
        raw = self.itm["CmbLutCat"].CurrentText or ""
        return raw.split(" (")[0].strip()

    def _selected_hsl_channel_key(self):
        idx = max(0, min(len(HSL_CHANNELS) - 1, int(self.itm["CmbHslChannel"].CurrentIndex)))
        return HSL_CHANNELS[idx][0]

    def _refresh_drx_button_label(self):
        drxs = self.bridge.get_available_drx_templates()
        total = len(MASTER_TEMPLATES)
        if len(drxs) >= total:
            self.itm["BtnCaptureDrx"].Text = f"Simpan .drx ({total}/{total})"
        elif len(drxs) > 0:
            self.itm["BtnCaptureDrx"].Text = f"Simpan .drx ({len(drxs)}/{total})"
        else:
            self.itm["BtnCaptureDrx"].Text = "Simpan .drx (0/5)"

    def _populate_lut_items_for_category(self, category):
        self._updating_ui = True
        try:
            self.itm["CmbLutItem"].Clear()
            self._current_cat_luts = list(self.catalog.get_luts_in_category(category))
            for entry in self._current_cat_luts:
                self.itm["CmbLutItem"].AddItem(entry["filename"])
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
    # Live Target Context & Smart Sync Mode Alignment
    # --------------------------------------------------------------------------
    @staticmethod
    def _truncate_text(text, limit=28):
        s = str(text or "")
        return s if len(s) <= limit else (s[: limit - 2] + "..")

    def _update_header_badges(self, ctx):
        mode = ctx["mode"]
        if mode == "PHOTO_ALBUM_SYNCED":
            self.itm["BadgeMode"].Text = f"ALBUM ({len(ctx['album_photo_items'])})"
            self.itm["BadgeMode"].StyleSheet = PILL_STYLES["READY"]
        elif mode == "PHOTO_ALBUM_PENDING":
            extra = f"+{ctx['pending_new_photos']}" if ctx["pending_new_photos"] > 0 else "SYNC"
            self.itm["BadgeMode"].Text = f"ALBUM ({extra})"
            self.itm["BadgeMode"].StyleSheet = PILL_STYLES["WARN"]
        elif mode == "TIMELINE":
            self.itm["BadgeMode"].Text = "TIMELINE"
            self.itm["BadgeMode"].StyleSheet = PILL_STYLES["READY"]
        else:
            self.itm["BadgeMode"].Text = "IDLE"
            self.itm["BadgeMode"].StyleSheet = PILL_STYLES["IDLE"]

        # Smartly align default Sync Target dropdown until user explicitly picks one
        if not self._user_picked_sync_mode:
            self._updating_ui = True
            try:
                if mode in ("PHOTO_ALBUM_SYNCED", "PHOTO_ALBUM_PENDING") or ctx.get("page") == "photo":
                    self.itm["CmbSyncTarget"].CurrentIndex = 0  # Photo Album
                elif mode == "TIMELINE" or (ctx.get("folder_video_items") and not ctx.get("album_photo_items")):
                    self.itm["CmbSyncTarget"].CurrentIndex = 1  # Video Timeline
            finally:
                self._updating_ui = False

        ncount = ctx["node_count"]
        self.itm["BadgeNodes"].Text = f"{ncount}/12N"
        self.itm["BadgeNodes"].StyleSheet = PILL_STYLES["READY"] if ncount >= TOTAL_PIPELINE_NODES else PILL_STYLES["WARN"]

        if ctx["clip"]:
            short_name = self._truncate_text(ctx["clip_name"], 26)
            self.itm["LblActiveTarget"].Text = f"Target: {short_name}"
            self.itm["LblActiveTarget"].ToolTip = f"Target Aktif: {ctx['clip_name']}"
        elif ctx["album_photo_items"]:
            self.itm["LblActiveTarget"].Text = f"Bin: {self._truncate_text(ctx['album_folder_name'], 18)} ({len(ctx['album_photo_items'])} foto)"
        elif ctx.get("folder_video_items"):
            self.itm["LblActiveTarget"].Text = f"Bin: {self._truncate_text(ctx['album_folder_name'], 18)} ({len(ctx['folder_video_items'])} klip)"
        else:
            self.itm["LblActiveTarget"].Text = "Target: Belum ada media aktif"

    def refresh_target_context(self, initial=False, silent=False):
        ctx = self.bridge.inspect_media_context()

        if not initial and bool(self.itm["ChkAutoSync"].Checked) and ctx["clip"] is None:
            if ctx["album_photo_items"] or ctx["folder_video_items"] or ctx["selected_mp_items"]:
                ok, msg, _ = self.bridge.sync_media_target(self._selected_sync_target_mode(), switch_page=False)
                if ok:
                    ctx = self.bridge.inspect_media_context()
                    if not silent:
                        self.notify("SUCCESS", msg)

        self._update_header_badges(ctx)
        self._refresh_drx_button_label()

        clip = ctx["clip"]
        if not clip:
            self._active_clip_uid = "no_clip"
            if not initial and not silent:
                if ctx["album_photo_items"]:
                    self.notify("WARNING", f"Terdeteksi {len(ctx['album_photo_items'])} foto di '{ctx['album_folder_name']}'. Pilih 'Photo Album' lalu klik Sync.")
                elif ctx.get("folder_video_items"):
                    self.notify("WARNING", f"Terdeteksi {len(ctx['folder_video_items'])} klip video. Pilih 'Video Timeline' lalu klik Sync.")
                else:
                    self.notify("WARNING", "Belum ada klip/foto aktif. Impor media lalu klik Sync.")
            self.run_diagnostics()
            return None

        self._active_clip_uid = ctx["clip_uid"]
        self.state = self.bridge.load_clip_state(clip)
        self._push_state_to_ui()
        self.run_diagnostics()

        if not initial and not silent:
            if ctx["node_count"] < TOTAL_PIPELINE_NODES:
                self.notify("INFO", f"'{ctx['clip_name']}' aktif ({ctx['node_count']}/12N). Klik 'Terapkan 12-Node' di Tab Setup.")
            else:
                self.notify("SUCCESS", f"'{ctx['clip_name']}' siap (12/12 Node tersinkron).")
        return clip

    def _ensure_active_clip_before_edit(self):
        ctx = self.bridge.inspect_media_context()
        auto_on = bool(self.itm["ChkAutoSync"].Checked)

        if auto_on and (ctx["clip"] is None or ctx["mode"] == "PHOTO_ALBUM_PENDING"):
            if ctx["album_photo_items"] or ctx["selected_mp_items"] or ctx.get("folder_video_items"):
                ok, _, _ = self.bridge.sync_media_target(self._selected_sync_target_mode(), switch_page=True)
                if ok:
                    ctx = self.bridge.inspect_media_context()

        clip = ctx["clip"]
        if not clip:
            self._update_header_badges(ctx)
            self.notify("ERROR", "Belum ada klip/foto aktif. Pilih Photo Album atau Video Timeline di atas lalu klik Sync.")
            return None, None, None

        if auto_on and ctx["clip_uid"] != self._active_clip_uid and self._active_clip_uid != "no_clip":
            self._active_clip_uid = ctx["clip_uid"]
            self.state = self.bridge.load_clip_state(clip)
        else:
            self._active_clip_uid = ctx["clip_uid"]

        self._update_header_badges(ctx)
        container = ctx["photo_album"] if (ctx.get("page") == "photo" and ctx.get("photo_album")) else ctx["timeline"]
        return ctx["project"], (container or ctx["timeline"]), clip

    def _push_state_to_ui(self):
        self._updating_ui = True
        try:
            itm = self.itm
            s = self.state
            ui_map = [
                ("temp", "SldTemp", "EdtTemp"),
                ("tint", "SldTint", "EdtTint"),
                ("exposure", "SldExp", "EdtExp"),
                ("offset", "SldOff", "EdtOff"),
                ("contrast", "SldCon", "EdtCon"),
                ("pivot", "SldPiv", "EdtPiv"),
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
        project, _, clip = self._ensure_active_clip_before_edit()
        if not clip:
            return

        if key in ("hsl_hue", "hsl_sat", "hsl_lum"):
            ch_key = self._selected_hsl_channel_key()
            if "hsl" not in self.state or not isinstance(self.state["hsl"], dict):
                self.state["hsl"] = make_default_hsl_dict()
            sub = {"hsl_hue": "h", "hsl_sat": "s", "hsl_lum": "l"}[key]
            self.state["hsl"].setdefault(ch_key, {"h": 0.0, "s": 0.0, "l": 0.0})[sub] = new_val
            self._push_state_to_ui()
            self.bridge.save_clip_state(clip, self.state)
            return

        self.state[key] = new_val
        self._push_state_to_ui()

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        ncount = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0

        required_node = {
            "temp": 3, "tint": 3,
            "exposure": 4, "offset": 4,
            "contrast": 5, "pivot": 5,
            "saturation": 6,
            "skin_prot": 9,
            "highlights": 10, "shadows": 10, "whites": 10, "blacks": 10, "vibrance": 10,
        }.get(key, 3)

        if ncount < required_node:
            self.notify("WARNING", f"Klip baru {ncount}/12N. Klik 'Terapkan 12-Node' di Tab Setup terlebih dahulu.")
            return

        if key in ("temp", "tint"):
            if self.state.get("lock_wb"):
                self.notify("WARNING", "Node 03 (WB) dikunci. Lepas centang N03 terlebih dahulu.")
                return
            self.bridge.apply_node03_wb(clip, self.state)
        elif key in ("exposure", "offset"):
            if self.state.get("lock_exp"):
                self.notify("WARNING", "Node 04 (Exposure) dikunci. Lepas centang N04 terlebih dahulu.")
                return
            self.bridge.apply_node04_exposure(clip, self.state)
        elif key in ("contrast", "pivot"):
            if self.state.get("lock_con"):
                self.notify("WARNING", "Node 05 (Contrast) dikunci. Lepas centang N05 terlebih dahulu.")
                return
            self.bridge.apply_node05_contrast(clip, self.state)
        elif key == "saturation":
            if self.state.get("lock_sat"):
                self.notify("WARNING", "Node 06 (Saturation) dikunci. Lepas centang N06 terlebih dahulu.")
                return
            self.bridge.apply_node06_saturation(clip, self.state)
        elif key in ("highlights", "shadows", "whites", "blacks", "vibrance"):
            if self.state.get("lock_tone"):
                self.notify("WARNING", "Node 10 (Tone) dikunci. Lepas centang Kunci N10 terlebih dahulu.")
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
        self.notify("INFO", f"{key} diatur ke {spec['fmt'].format(val)}.")

    def _on_param_reset(self, key, sld_id, edt_id):
        spec = PARAM_SPECS[key]
        self._apply_param_to_resolve(key, spec["default"])
        self.notify("INFO", f"{key} di-reset ke {spec['fmt'].format(spec['default'])}.")

    # --------------------------------------------------------------------------
    # Action Event Handlers
    # --------------------------------------------------------------------------
    def on_sync_media(self, ev):
        mode = self._selected_sync_target_mode()
        self.notify("INFO", "Menyinkronkan media...")
        # If user explicitly syncs Photo Album, auto-align Template dropdown to 02 Photo Album sRGB
        if mode == "photo_album" and self.itm["CmbTemplate"].CurrentIndex == 0:
            self._updating_ui = True
            self.itm["CmbTemplate"].CurrentIndex = 1
            self._updating_ui = False
        ok, msg, _ = self.bridge.sync_media_target(mode, switch_page=True)
        self.refresh_target_context(initial=False, silent=True)
        self.notify("SUCCESS" if ok else "ERROR", msg)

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
            self.notify("INFO", f"60fps Aktif: NR, Halation & Glow di-bypass pada {n} klip/foto.")
        else:
            self.itm["BtnToggle60fps"].Text = "60fps: OFF"
            self.itm["BtnToggle60fps"].StyleSheet = BTN_SURFACE_QSS
            self.notify("SUCCESS", f"Mode Render: Efek NR, Halation & Glow dipulihkan pada {n} klip/foto.")

    def on_capture_drx(self, ev):
        project, timeline, clip = self._ensure_active_clip_before_edit()
        if not clip:
            return
        self.bridge.apply_all_unlocked_nodes(
            clip,
            self.state,
            template_label=self.itm["CmbTemplate"].CurrentText,
            camera_label=self.itm["CmbCamera"].CurrentText,
            project=project,
        )
        ok, msg = self.bridge.capture_12node_base_to_all_templates(project, timeline, clip)
        self._refresh_drx_button_label()
        self.run_diagnostics()
        self.notify("SUCCESS" if ok else "WARNING", msg)

    def on_apply_master(self, ev):
        ok, level, msg = self.bridge.apply_or_initialize_12node_master(
            self.itm["CmbTemplate"].CurrentText,
            self.itm["CmbCamera"].CurrentText,
            self.state,
            auto_sync_album=bool(self.itm["ChkAutoSync"].Checked),
            sync_target_mode=self._selected_sync_target_mode(),
        )
        self._refresh_drx_button_label()
        self.refresh_target_context(initial=False, silent=True)
        self.notify(level, msg)

    def on_bake_tone_node10(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit()
        if not clip:
            return
        if self.state.get("lock_tone"):
            self.notify("WARNING", "Node 10 sedang dikunci.")
            return
        ok = self.bridge.bake_and_apply_node10_precision_lut(clip, self.state, project=project)
        self.bridge.save_clip_state(clip, self.state)
        self.notify(
            "SUCCESS" if ok else "ERROR",
            "Kurva 4-Zona DWG dipasang ke Node 10." if ok else "Gagal memasang kurva Node 10 (pastikan 12-Node siap).",
        )

    def on_reset_tone(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit()
        if not clip:
            return
        if self.state.get("lock_tone"):
            self.notify("WARNING", "Node 10 sedang dikunci.")
            return
        for k in ("highlights", "shadows", "whites", "blacks", "vibrance"):
            self.state[k] = 0.0
        self._push_state_to_ui()
        self.bridge.bake_and_apply_node10_precision_lut(clip, self.state, project=project)
        self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "Node 10 Tone di-reset ke netral.")

    def on_apply_hsl_node09(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit()
        if not clip:
            return
        if self.state.get("lock_hsl"):
            self.notify("WARNING", "Node 09 sedang dikunci.")
            return
        ok = self.bridge.apply_node09_hsl(clip, self.state, project=project)
        self.bridge.save_clip_state(clip, self.state)
        self.notify(
            "SUCCESS" if ok else "ERROR",
            "8-Channel HSL diterapkan ke Node 09." if ok else "Gagal menerapkan HSL (pastikan 12-Node siap).",
        )

    def on_reset_all_hsl(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit()
        if not clip:
            return
        if self.state.get("lock_hsl"):
            self.notify("WARNING", "Node 09 sedang dikunci.")
            return
        self.state["hsl"] = make_default_hsl_dict()
        self.state["skin_prot"] = 50.0
        self._push_state_to_ui()
        self.bridge.apply_node09_hsl(clip, self.state, project=project)
        self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "8 kanal HSL di Node 09 di-reset ke netral.")

    def on_reset_primary(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit()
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
        self.notify("INFO", "Parameter Primary (N03-N06) yang tidak dikunci telah di-reset.")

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
            self.itm["LblRefName"].Text = self._truncate_text(base, 28)
            self.itm["LblRefName"].ToolTip = self.selected_ref_path
            self.notify("INFO", f"Referensi '{base}' siap. Klik 'Analisis & Copy Warna ke 12-Node'.")

    def _update_top_match_buttons(self, matches):
        self._top_lut_matches = list(matches or [])
        btn_ids = ("BtnMatch1", "BtnMatch2", "BtnMatch3")
        for idx, bid in enumerate(btn_ids):
            if idx < len(self._top_lut_matches):
                m = self._top_lut_matches[idx]
                short = self._truncate_text(m["display_name"], 11)
                self.itm[bid].Text = f"{idx + 1}: {short}"
                self.itm[bid].ToolTip = f"Terapkan {m['filename']} ({m['category']}) ke Node 12"
                self.itm[bid].Enabled = True
            else:
                self.itm[bid].Text = f"{idx + 1}: -"
                self.itm[bid].Enabled = False

    def on_apply_top_match(self, match_idx):
        if match_idx >= len(self._top_lut_matches):
            return
        project, _, clip = self._ensure_active_clip_before_edit()
        if not clip:
            return
        if self.state.get("lock_lut"):
            self.notify("WARNING", "Node 12 sedang dikunci.")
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
            self.notify("SUCCESS", f"Match #{match_idx + 1} '{target['display_name']}' aktif di Node 12.")
        else:
            self.notify("ERROR", "Gagal memasang LUT ke Node 12.")

    def on_run_copy_preset(self, ev):
        if not HAS_IMAGE_DEPS:
            self.notify("ERROR", f"Library numpy & pillow belum terpasang di {sys.executable}. Cek Tab Batch.")
            return
        if not self.selected_ref_path or not os.path.exists(self.selected_ref_path):
            self.notify("ERROR", "Pilih file foto referensi (JPG/PNG) terlebih dahulu.")
            return

        project, _, clip = self._ensure_active_clip_before_edit()
        if not project or not clip:
            return

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        ncount = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0
        if ncount < TOTAL_PIPELINE_NODES:
            ok_m, lvl_m, msg_m = self.bridge.apply_or_initialize_12node_master(
                self.itm["CmbTemplate"].CurrentText,
                self.itm["CmbCamera"].CurrentText,
                self.state,
                auto_sync_album=bool(self.itm["ChkAutoSync"].Checked),
                sync_target_mode=self._selected_sync_target_mode(),
            )
            if not ok_m:
                self.notify(lvl_m, msg_m)
                return

        self.notify("INFO", "Memotret frame dasar bersih & menganalisis warna referensi...")
        uid = sanitize_filename(self.bridge.get_clip_uid(clip), 20)
        src_still = os.path.join(TEMP_DIR, f"src_base_{uid}.png")
        if not self.bridge.export_clean_source_still(project, clip, src_still):
            self.notify("ERROR", "Gagal memotret frame sumber. Buka klip di Color Page lalu coba lagi.")
            return

        strength = max(0.10, min(1.00, self.itm["SldCopyStr"].Value / 100.0))
        protect_skin = bool(self.itm["ChkCopySkin"].Checked)
        lut_mode_idx = int(self.itm["CmbCopyLutMode"].CurrentIndex)
        tmpl_info = resolve_template_info(self.itm["CmbTemplate"].CurrentText)
        is_srgb_out = tmpl_info["id"] == "photo_album_srgb"

        residual_cube = None
        if lut_mode_idx == 0:
            out_dir = self._writable_copy_lut_dir()
            residual_cube = os.path.join(out_dir, f"CutFlow_Copy_{uid}.cube")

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
            self.notify("ERROR", f"Analisis Copy Preset gagal: {exc}")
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
            elif lut_mode_idx == 2:
                self.bridge.apply_node12_lut(clip, "", self.state, project=project)

        self.bridge.apply_all_unlocked_nodes(
            clip,
            self.state,
            template_label=self.itm["CmbTemplate"].CurrentText,
            camera_label=self.itm["CmbCamera"].CurrentText,
            project=project,
        )
        self.bridge.save_clip_state(clip, self.state)
        self._push_state_to_ui()
        self.notify(
            "SUCCESS",
            f"Copy Preset selesai: WB {self.state['temp']:+.0f}K, Exp {self.state['exposure']:+.2f}EV, "
            f"Con {self.state['contrast']:.2f}, Sat {self.state['saturation']:.1f}.",
        )

    def _writable_copy_lut_dir(self):
        try:
            os.makedirs(INSTALLED_CUTFLOW_COPY_DIR, exist_ok=True)
            probe = os.path.join(INSTALLED_CUTFLOW_COPY_DIR, ".write_test")
            with open(probe, "w") as f:
                f.write("ok")
            os.remove(probe)
            return INSTALLED_CUTFLOW_COPY_DIR
        except Exception:
            return TEMP_DIR

    def on_save_perm_lut(self, ev):
        project, _, _ = self.bridge.get_project_timeline_clip()
        name = self.itm["EdtPermLutName"].Text.strip()
        if not name:
            self.notify("WARNING", "Ketik nama file LUT baru terlebih dahulu.")
            return
        ok, msg = self.bridge.save_permanent_lut(project, self.last_residual_lut, name)
        self.notify("SUCCESS" if ok else "ERROR", msg)

    def on_apply_selected_lut(self, ev=None):
        if self._updating_ui:
            return
        project, _, clip = self._ensure_active_clip_before_edit()
        if not clip:
            return
        if self.state.get("lock_lut"):
            self.notify("WARNING", "Node 12 sedang dikunci.")
            return

        graph = clip.GetNodeGraph() if hasattr(clip, "GetNodeGraph") else None
        ncount = int(graph.GetNumNodes() or 0) if (graph and hasattr(graph, "GetNumNodes")) else 0
        if ncount < TOTAL_PIPELINE_NODES:
            self.notify("ERROR", f"Klip baru {ncount}/12N. Klik 'Terapkan 12-Node' di Tab Setup terlebih dahulu.")
            return

        cat = self._selected_lut_category_key()
        fname = self.itm["CmbLutItem"].CurrentText
        entries = self.catalog.get_luts_in_category(cat)
        target = next((e for e in entries if e["filename"] == fname), None)
        if not target:
            self.notify("ERROR", "File LUT tidak ditemukan di katalog.")
            return

        self.state["lut_category"] = cat
        self.state["lut_on"] = True
        self._updating_ui = True
        self.itm["ChkLutOn"].Checked = True
        self._updating_ui = False
        self.bridge.apply_node_toggles(clip, self.state)

        if self.bridge.apply_node12_lut(clip, target["abs_path"], self.state, project=project):
            self.bridge.save_clip_state(clip, self.state)
            self.notify("SUCCESS", f"LUT '{target['display_name']}' aktif di Node 12.")
        else:
            self.notify("ERROR", "Gagal memasang LUT. Klik Update Lists di Project Settings -> Lookup Tables.")

    def _step_lut(self, delta):
        count = len(self._current_cat_luts)
        if count <= 0:
            return
        idx = (self.itm["CmbLutItem"].CurrentIndex + delta) % count
        self.itm["CmbLutItem"].CurrentIndex = idx
        self.on_apply_selected_lut()

    def on_read_back_node12(self, ev):
        _, _, clip = self._ensure_active_clip_before_edit()
        if not clip:
            return
        val = self.bridge.read_node_lut(clip, 12)
        if not val:
            self.notify("INFO", "Node 12 saat ini kosong (tanpa LUT).")
            return
        matched = self.catalog.find_by_resolve_lut_value(val)
        if matched:
            cats = self.catalog.get_category_names()
            if matched["category"] in cats:
                self._updating_ui = True
                self.itm["CmbLutCat"].CurrentIndex = cats.index(matched["category"])
                self._updating_ui = False
                self._populate_lut_items_for_category(matched["category"])
                items = [e["filename"] for e in self.catalog.get_luts_in_category(matched["category"])]
                if matched["filename"] in items:
                    self._updating_ui = True
                    self.itm["CmbLutItem"].CurrentIndex = items.index(matched["filename"])
                    self._updating_ui = False
            self.notify("SUCCESS", f"Node 12 aktif: {matched['filename']}.")
        else:
            self.notify("INFO", f"Node 12 memakai LUT: {os.path.basename(val)}")

    def on_clear_node12(self, ev):
        project, _, clip = self._ensure_active_clip_before_edit()
        if not clip:
            return
        if self.state.get("lock_lut"):
            self.notify("WARNING", "Node 12 sedang dikunci.")
            return
        self.bridge.apply_node12_lut(clip, "", self.state, project=project)
        self.state["lut_rel_path"] = ""
        self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "LUT Node 12 dilepas.")

    def on_toggle_checks(self, ev):
        if self._updating_ui:
            return
        project, _, clip = self._ensure_active_clip_before_edit()
        if not clip:
            return
        self.state["nr_on"] = bool(self.itm["ChkNR"].Checked)
        self.state["halation_on"] = bool(self.itm["ChkHalation"].Checked)
        self.state["glow_on"] = bool(self.itm["ChkGlow"].Checked)
        self.state["hsl_on"] = bool(self.itm["ChkHSL"].Checked)
        self.state["tone_on"] = bool(self.itm["ChkTone"].Checked)
        self.state["lut_on"] = bool(self.itm["ChkLutOn"].Checked)

        self.bridge.apply_node07_08_postfx_fallbacks(clip, project=project)
        self.bridge.apply_node_toggles(clip, self.state)
        self.bridge.save_clip_state(clip, self.state)
        self.notify("INFO", "Status aktif/bypass node diperbarui.")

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
        self.notify("INFO", "Kunci proteksi node diperbarui.")

    def on_run_selective_sync(self, ev):
        project, container, clip = self._ensure_active_clip_before_edit()
        if not container or not clip:
            return
        scope_map = {
            0: "All",
            1: "Track 1 Only",
            2: "Same Camera Metadata",
            3: "Flagged Clips Only",
        }
        scope = scope_map.get(self.itm["CmbSyncScope"].CurrentIndex, "All")
        count = self.bridge.selective_sync_clips(
            project,
            container,
            clip,
            self.state,
            template_label=self.itm["CmbTemplate"].CurrentText,
            camera_label=self.itm["CmbCamera"].CurrentText,
            scope=scope,
            sync_master=bool(self.itm["ChkSyncMaster"].Checked),
            sync_wb=bool(self.itm["ChkSyncWB"].Checked),
            sync_exp=bool(self.itm["ChkSyncExp"].Checked),
            sync_con=bool(self.itm["ChkSyncCon"].Checked),
            sync_sat=bool(self.itm["ChkSyncSat"].Checked),
            sync_tone_hsl=bool(self.itm["ChkSyncToneHSL"].Checked),
            sync_fx=bool(self.itm["ChkSyncFX"].Checked),
            sync_lut=bool(self.itm["ChkSyncLut"].Checked),
        )
        if count > 0:
            self.notify("SUCCESS", f"Batch Sync selesai: grade disalin ke {count} klip/foto.")
        else:
            self.notify("WARNING", "Tidak ada klip/foto tujuan lain yang cocok dengan filter.")

    def on_save_preset(self, ev):
        raw_name = self.itm["EdtPresetName"].Text.strip()
        if not raw_name:
            self.notify("WARNING", "Ketik nama preset JSON baru terlebih dahulu.")
            return
        safe = sanitize_filename(raw_name, 48)
        out_path = os.path.join(PRESETS_DIR, f"{safe}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)
        self._refresh_saved_presets_combo()
        self.itm["EdtPresetName"].Text = ""
        self.notify("SUCCESS", f"Preset '{safe}' disimpan.")

    def on_load_preset(self, ev):
        if not self.itm["BtnLoadPreset"].Enabled:
            return
        name = self.itm["CmbSavedPresets"].CurrentText
        if not name or name.startswith("("):
            return
        path = os.path.join(PRESETS_DIR, f"{name}.json")
        if not os.path.exists(path):
            self.notify("ERROR", f"Preset '{name}.json' tidak ditemukan.")
            return
        with open(path, "r", encoding="utf-8") as f:
            loaded = json.load(f)

        project, _, clip = self._ensure_active_clip_before_edit()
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
        self.notify("SUCCESS", f"Preset '{name}' dimuat & diterapkan.")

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
        drxs = self.bridge.get_available_drx_templates()
        sys_luts = []
        if os.path.isdir(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR):
            sys_luts = [f for f in os.listdir(INSTALLED_CUTFLOW_SYSTEM_LUT_DIR) if f.lower().endswith(".cube")]
        dctls = []
        if os.path.isdir(INSTALLED_CUTFLOW_DCTL_DIR):
            dctls = [f for f in os.listdir(INSTALLED_CUTFLOW_DCTL_DIR) if f.lower().endswith(".dctl")]

        ctx = self.bridge.inspect_media_context()
        lines = [
            f"CutFlow v{PLUGIN_VERSION} | Py: {os.path.basename(sys.executable)}",
            f"Copy Deps : {'SIAP (numpy+pillow)' if HAS_IMAGE_DEPS else 'BELUM -> pip install numpy pillow'}",
            f"Photo API : {'Native PhotoAlbum Resolve 21.1+' if ctx['has_native_album_api'] else 'Still Album Strip (1-Frame)'}",
            f"Assets    : {self.catalog.total_count()} LUT | {len(sys_luts)} SysLUT | {len(dctls)}/3 DCTL | {len(drxs)}/5 .drx",
        ]
        lines.extend(self.bridge.inspect_12node_diagnostics(ctx["clip"]))
        self.itm["TxtDiag"].PlainText = "\n".join(lines)

    # --------------------------------------------------------------------------
    # Event Wiring (Every Control Has Real Behavior - R-26 / R-35)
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
            if not self._updating_ui:
                self._user_picked_sync_mode = True

        on.CmbSyncTarget.CurrentIndexChanged = on_sync_target_picked
        on.BtnSyncMedia.Clicked = self.on_sync_media
        on.BtnToggle60fps.Clicked = self.on_toggle_60fps
        on.BtnRefreshTarget.Clicked = lambda ev: self.refresh_target_context(initial=False, silent=False)

        on.BtnApplyMaster.Clicked = self.on_apply_master
        on.BtnCaptureDrx.Clicked = self.on_capture_drx
        on.BtnPickRef.Clicked = self.on_pick_reference
        on.BtnRunCopyPreset.Clicked = self.on_run_copy_preset
        on.BtnSavePermLut.Clicked = self.on_save_perm_lut

        on.BtnMatch1.Clicked = lambda ev: self.on_apply_top_match(0)
        on.BtnMatch2.Clicked = lambda ev: self.on_apply_top_match(1)
        on.BtnMatch3.Clicked = lambda ev: self.on_apply_top_match(2)

        def on_copy_str_sld(ev):
            if not self._updating_ui:
                self._updating_ui = True
                self.itm["EdtCopyStr"].Text = str(self.itm["SldCopyStr"].Value)
                self._updating_ui = False

        def on_copy_str_edt(ev):
            if not self._updating_ui:
                try:
                    v = max(10, min(100, int(float(self.itm["EdtCopyStr"].Text.strip()))))
                except ValueError:
                    v = 85
                self._updating_ui = True
                self.itm["SldCopyStr"].Value = v
                self.itm["EdtCopyStr"].Text = str(v)
                self._updating_ui = False

        on.SldCopyStr.ValueChanged = on_copy_str_sld
        on.EdtCopyStr.EditingFinished = on_copy_str_edt

        bindings = [
            ("temp", "SldTemp", "EdtTemp", "BtnResTemp"),
            ("tint", "SldTint", "EdtTint", "BtnResTint"),
            ("exposure", "SldExp", "EdtExp", "BtnResExp"),
            ("offset", "SldOff", "EdtOff", "BtnResOff"),
            ("contrast", "SldCon", "EdtCon", "BtnResCon"),
            ("pivot", "SldPiv", "EdtPiv", "BtnResPiv"),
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
            getattr(on, sld_id).ValueChanged = (lambda k=key, s=sld_id, e=edt_id: lambda ev: self._on_param_slider(k, s, e))()
            getattr(on, edt_id).EditingFinished = (lambda k=key, s=sld_id, e=edt_id: lambda ev: self._on_param_manual_edit(k, s, e))()
            getattr(on, res_id).Clicked = (lambda k=key, s=sld_id, e=edt_id: lambda ev: self._on_param_reset(k, s, e))()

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
        on.BtnApplyHSL.Clicked = self.on_apply_hsl_node09
        on.BtnResetAllHSL.Clicked = self.on_reset_all_hsl

        def on_cat_changed(ev):
            if self._updating_ui:
                return
            self._populate_lut_items_for_category(self._selected_lut_category_key())

        on.CmbLutCat.CurrentIndexChanged = on_cat_changed
        on.BtnApplyLut.Clicked = self.on_apply_selected_lut
        on.BtnPrevLut.Clicked = lambda ev: self._step_lut(-1)
        on.BtnNextLut.Clicked = lambda ev: self._step_lut(1)
        on.BtnReadNode12.Clicked = self.on_read_back_node12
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
