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

from .constants import (
    CATEGORY_FRIENDLY_NAMES,
    INSTALLED_CUTFLOW_COPY_DIR,
    INSTALLED_CUTFLOW_LUT_DIR,
    RESOLVE_LUT_ROOT,
    STATE_CACHE_DIR,
    USER_CUSTOM_LUTS_DIR,
    USER_WORK_DIR,
    format_cutflow_lut_filename,
)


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
