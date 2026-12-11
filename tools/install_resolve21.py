#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.4.0 - Automated Installer for DaVinci Resolve 21 Studio (Windows & macOS)
1. Builds dist/CutFlow_Panel.py (8 modules: Multi-Template PowerGrade DRX Builder, Plan B Photo Album
   Sequence Detector & Gallery Driver, Reference Color Solver, 244-LUT Catalog, Teal English UI)
2. Pre-generates all 4 Node Grade Master .drx Templates (8, 12, 14, and 20-Node Parallel PowerGrade)
   plus 3 Output CST .drx profiles with companion .png thumbnails
3. Pre-bakes System Color Science .cube LUTs & deploys 3 DWG DCTL shaders
4. Deploys CutFlow_Panel.py to Resolve Scripts (Utility & Color)
5. Syncs all 36 categories (244 Lancea_*.cube LUTs) to Support/LUT/CutFlow/, removing obsolete pre-v1.4 folders/files
6. Prepares ~/CutFlow_Studio/ working directories & verifies Python dependencies
"""

import os
import sys
import json
import shutil
import platform
from datetime import datetime

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from tools.build_single_file import build_bundle
from src.core.constants import DEFAULT_NODE_TEMPLATE_LABEL, MASTER_TEMPLATES, NODE_GRADE_TEMPLATES, PLUGIN_VERSION
from src.color_engine.system_luts import build_all_system_luts
from src.color_engine.drx_builder import build_cutflow_12node_drx


LEGACY_UNLABELED_DRX_NAMES = (
    "01_Full_12Node_PostProd.drx",
    "02_Photo_Album_sRGB.drx",
    "03_Fast_Social_60fps.drx",
    "04_Analog_Film_HalationGlow.drx",
    "05_Rec709_Direct.drx",
)


def get_resolve_paths():
    system = platform.system()
    if system == "Darwin":
        base_sys = "/Library/Application Support/Blackmagic Design/DaVinci Resolve"
        base_usr = os.path.expanduser("~/Library/Application Support/Blackmagic Design/DaVinci Resolve")
        lut_root = os.path.join(base_sys, "LUT")
        scripts_sys = os.path.join(base_sys, "Fusion", "Scripts")
        scripts_usr = os.path.join(base_usr, "Fusion", "Scripts")
    else:
        program_data = os.environ.get("PROGRAMDATA", r"C:\ProgramData")
        appdata = os.environ.get("APPDATA", os.path.expanduser(r"~\AppData\Roaming"))
        base_sys = os.path.join(program_data, "Blackmagic Design", "DaVinci Resolve")
        base_usr = os.path.join(appdata, "Blackmagic Design", "DaVinci Resolve", "Support")
        lut_root = os.path.join(base_sys, "Support", "LUT")
        scripts_sys = os.path.join(base_sys, "Fusion", "Scripts")
        scripts_usr = os.path.join(base_usr, "Fusion", "Scripts")

    return {
        "base_sys": base_sys,
        "lut_root": lut_root,
        "scripts_sys_util": os.path.join(scripts_sys, "Utility"),
        "scripts_sys_color": os.path.join(scripts_sys, "Color"),
        "scripts_usr_util": os.path.join(scripts_usr, "Utility"),
        "scripts_usr_color": os.path.join(scripts_usr, "Color"),
    }


def try_copy_file(src, dst_dir, filename=None):
    fname = filename or os.path.basename(src)
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, fname)
    shutil.copy2(src, dst)
    return dst


def run_installation():
    report = {
        "version": PLUGIN_VERSION,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "python_executable": sys.executable,
        "python_version": sys.version.split()[0],
        "os": f"{platform.system()} {platform.release()}",
        "bundle_path": "",
        "generated_master_drxs": [],
        "installed_scripts": [],
        "installed_dctls": [],
        "installed_system_luts": 0,
        "installed_lut_categories": 0,
        "installed_lut_files": 0,
        "removed_legacy_luts": 0,
        "installed_lut_target": "",
        "runtime_dirs": [],
        "dependencies": {},
        "warnings": [],
    }

    print("=" * 76)
    print(f" CutFlow Studio v{PLUGIN_VERSION} - DaVinci Resolve 21 Studio Automated Installer")
    print("=" * 76)

    # 1. Bundle dist/CutFlow_Panel.py
    bundle_path = build_bundle()
    report["bundle_path"] = bundle_path

    # 2. Prepare ~/CutFlow_Studio user working folders & pre-generate 4 PowerGrade .drx + 3 CST .drx files
    work_root = os.path.join(os.path.expanduser("~"), "CutFlow_Studio")
    for sub in ("Master_Templates", "Presets", "State_Cache", "Temp", "Custom_LUTs"):
        p = os.path.join(work_root, sub)
        os.makedirs(p, exist_ok=True)
        report["runtime_dirs"].append(p)

    master_drx_dir = os.path.join(work_root, "Master_Templates")
    for old_drx in LEGACY_UNLABELED_DRX_NAMES:
        old_p = os.path.join(master_drx_dir, old_drx)
        if os.path.exists(old_p):
            try:
                os.remove(old_p)
            except OSError:
                pass

    for n_lbl, n_info in NODE_GRADE_TEMPLATES.items():
        out_drx = os.path.join(master_drx_dir, n_info["file"])
        build_cutflow_12node_drx(
            out_drx,
            template_label="Standard Video (Rec.709)",
            camera_label="Standard / Non-LOG (Rec.709)",
            node_template_label=n_lbl,
        )
        report["generated_master_drxs"].append(out_drx)
        print(f"[DRX OK]    Generated {n_info['num_nodes']}-Node PowerGrade Template -> {out_drx}")

    for tmpl_label, tmpl_info in MASTER_TEMPLATES.items():
        cam_default = (
            "Camera / Phone Photo (sRGB)"
            if tmpl_info["id"] == "photo_album_srgb"
            else "Standard / Non-LOG (Rec.709)"
        )
        out_drx = os.path.join(master_drx_dir, tmpl_info["file"])
        build_cutflow_12node_drx(
            out_drx,
            template_label=tmpl_label,
            camera_label=cam_default,
            node_template_label=DEFAULT_NODE_TEMPLATE_LABEL,
        )
        report["generated_master_drxs"].append(out_drx)
        print(f"[DRX OK]    Generated CST Profile .drx -> {out_drx}")

    spec_json = os.path.join(ROOT_DIR, "assets", "master_templates", "TEMPLATE_SPECS.json")
    if os.path.exists(spec_json):
        try_copy_file(spec_json, master_drx_dir)

    paths = get_resolve_paths()

    # 3. Install CutFlow_Panel.py to Resolve Scripts (Utility + Color)
    deployed_sys = False
    for target_key in ("scripts_sys_util", "scripts_sys_color"):
        tdir = paths[target_key]
        try:
            dst = try_copy_file(bundle_path, tdir, "CutFlow_Panel.py")
            report["installed_scripts"].append(dst)
            deployed_sys = True
            print(f"[SCRIPT OK] Installed -> {dst}")
        except PermissionError:
            report["warnings"].append(f"Permission denied writing to {tdir}; using user AppData script folder.")
        except Exception as exc:
            report["warnings"].append(f"Could not write to {tdir}: {exc}")

    if not deployed_sys:
        for target_key in ("scripts_usr_util", "scripts_usr_color"):
            tdir = paths[target_key]
            try:
                dst = try_copy_file(bundle_path, tdir, "CutFlow_Panel.py")
                report["installed_scripts"].append(dst)
                print(f"[SCRIPT USER OK] Installed -> {dst}")
            except Exception as exc:
                report["warnings"].append(f"User script install failed ({tdir}): {exc}")

    # 4. Pre-bake CutFlow_System fallback transforms & CutFlow_Dynamic folder
    sys_lut_dir = os.path.join(paths["lut_root"], "CutFlow_System")
    dyn_lut_dir = os.path.join(paths["lut_root"], "CutFlow_Dynamic")
    try:
        os.makedirs(dyn_lut_dir, exist_ok=True)
        sys_luts = build_all_system_luts(sys_lut_dir)
        report["installed_system_luts"] = len(sys_luts)
        print(f"[SYSLUT OK] Pre-baked {len(sys_luts)} System LUTs -> {sys_lut_dir}")
    except PermissionError:
        fallback_sys = os.path.join(work_root, "CutFlow_System")
        sys_luts = build_all_system_luts(fallback_sys)
        report["installed_system_luts"] = len(sys_luts)
        report["warnings"].append(f"System LUTs staged at {fallback_sys} (run as Admin to place in ProgramData).")

    # 5. Install 3 Custom DWG DCTL Shaders
    dctl_src_dir = os.path.join(ROOT_DIR, "assets", "dctl")
    dctl_dst_dir = os.path.join(paths["lut_root"], "CutFlow_DCTL")
    if os.path.isdir(dctl_src_dir):
        try:
            os.makedirs(dctl_dst_dir, exist_ok=True)
            for fname in sorted(os.listdir(dctl_src_dir)):
                if fname.lower().endswith(".dctl"):
                    dst = try_copy_file(os.path.join(dctl_src_dir, fname), dctl_dst_dir)
                    report["installed_dctls"].append(dst)
                    print(f"[DCTL OK]   Installed -> {dst}")
        except PermissionError:
            fallback_dctl = os.path.join(work_root, "CutFlow_DCTL")
            os.makedirs(fallback_dctl, exist_ok=True)
            for fname in sorted(os.listdir(dctl_src_dir)):
                if fname.lower().endswith(".dctl"):
                    dst = try_copy_file(os.path.join(dctl_src_dir, fname), fallback_dctl)
                    report["installed_dctls"].append(dst)

    # 6. Sync all 36 categories / 244 Lancea_*.cube LUTs & clean obsolete pre-v1.4 categories/files
    lut_src_root = os.path.join(ROOT_DIR, "LUT CutFlow")
    lut_dst_root = os.path.join(paths["lut_root"], "CutFlow")
    copy_preset_dir = os.path.join(paths["lut_root"], "CutFlow_CopyPresets")

    if os.path.isdir(lut_src_root):
        target_lut_root = lut_dst_root
        try:
            os.makedirs(target_lut_root, exist_ok=True)
            os.makedirs(copy_preset_dir, exist_ok=True)
            probe = os.path.join(target_lut_root, ".cutflow_write_test")
            with open(probe, "w", encoding="utf-8") as f:
                f.write("ok")
            os.remove(probe)
        except PermissionError:
            target_lut_root = os.path.join(work_root, "CutFlow_LUTs")
            os.makedirs(target_lut_root, exist_ok=True)

        valid_src_cats = {
            c for c in os.listdir(lut_src_root) if os.path.isdir(os.path.join(lut_src_root, c))
        }

        removed_legacy = 0
        # Remove obsolete category directories from earlier versions that are no longer in LUT CutFlow/
        for existing_cat in list(os.listdir(target_lut_root)):
            existing_cat_dir = os.path.join(target_lut_root, existing_cat)
            if os.path.isdir(existing_cat_dir) and existing_cat not in valid_src_cats:
                try:
                    for old_f in os.listdir(existing_cat_dir):
                        if old_f.lower().endswith(".cube"):
                            removed_legacy += 1
                    shutil.rmtree(existing_cat_dir)
                except OSError:
                    pass

        cat_count = 0
        lut_count = 0
        for cat_name in sorted(valid_src_cats):
            src_cat = os.path.join(lut_src_root, cat_name)
            dst_cat = os.path.join(target_lut_root, cat_name)
            os.makedirs(dst_cat, exist_ok=True)

            valid_src_files = {f for f in os.listdir(src_cat) if f.lower().endswith(".cube")}
            for existing_f in list(os.listdir(dst_cat)):
                if existing_f.lower().endswith(".cube") and existing_f not in valid_src_files:
                    try:
                        os.remove(os.path.join(dst_cat, existing_f))
                        removed_legacy += 1
                    except OSError:
                        pass

            cat_has_files = False
            for fname in sorted(valid_src_files):
                shutil.copy2(os.path.join(src_cat, fname), os.path.join(dst_cat, fname))
                lut_count += 1
                cat_has_files = True
            if cat_has_files:
                cat_count += 1

        report["installed_lut_categories"] = cat_count
        report["installed_lut_files"] = lut_count
        report["removed_legacy_luts"] = removed_legacy
        report["installed_lut_target"] = target_lut_root
        print(
            f"[LUT OK]    Synced {lut_count} .cube LUTs across {cat_count} categories "
            f"(cleaned {removed_legacy} legacy files) -> {target_lut_root}"
        )

    # 7. Check numpy & pillow dependencies for Reference Color Match
    for pkg, import_name in (("numpy", "numpy"), ("pillow", "PIL")):
        try:
            mod = __import__(import_name)
            ver = getattr(mod, "__version__", "installed")
            report["dependencies"][pkg] = f"OK ({ver})"
        except ImportError:
            report["dependencies"][pkg] = "MISSING"
            report["warnings"].append(
                f"Python package '{pkg}' is missing in {sys.executable}. "
                f"Run: \"{sys.executable}\" -m pip install numpy pillow"
            )

    manifest_path = os.path.join(ROOT_DIR, "dist", "install_report.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("-" * 76)
    print(f" Python      : {report['python_executable']} (v{report['python_version']})")
    print(f" Dependencies: numpy={report['dependencies'].get('numpy')}, pillow={report['dependencies'].get('pillow')}")
    print(f" Master DRXs : {len(report['generated_master_drxs'])} labeled CST & PowerGrade .drx templates generated")
    print(f" Scripts     : {len(report['installed_scripts'])} location(s)")
    print(f" Built-in LUT: {report['installed_lut_files']} .cube files ({report['installed_lut_categories']} categories)")
    print(f" Work Folder : {work_root}")
    if report["warnings"]:
        print(" Warnings:")
        for w in report["warnings"]:
            print(f"   ! {w}")
    print("=" * 76)
    return report


if __name__ == "__main__":
    run_installation()
