#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.2.0 - Automated Installer for DaVinci Resolve 21 Studio (Windows & macOS)
1. Builds dist/CutFlow_Panel.py (6 modules including QSS Dark Studio UI & Photo Album Sync)
2. Pre-bakes 11 System Color Science .cube LUTs (CST_IN Camera->DWG, CST_OUT DWG->Rec709/sRGB, FX N07/N08)
3. Deploys CutFlow_Panel.py to Resolve Scripts (Utility & Color)
4. Deploys 3 DWG DCTL shaders to Resolve Support/LUT/CutFlow_DCTL/
5. Deploys all 13 categories (101 .cube LUTs) from 'LUT CutFlow/' to Support/LUT/CutFlow/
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
from src.color_engine.system_luts import build_all_system_luts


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
        "version": "1.2.0",
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "python_executable": sys.executable,
        "python_version": sys.version.split()[0],
        "os": f"{platform.system()} {platform.release()}",
        "bundle_path": "",
        "installed_scripts": [],
        "installed_dctls": [],
        "installed_system_luts": 0,
        "installed_lut_categories": 0,
        "installed_lut_files": 0,
        "installed_lut_target": "",
        "runtime_dirs": [],
        "dependencies": {},
        "warnings": [],
    }

    print("=" * 76)
    print(" CutFlow Studio v1.2.0 - DaVinci Resolve 21 Studio Automated Installer")
    print("=" * 76)

    # 1. Bundle dist/CutFlow_Panel.py
    bundle_path = build_bundle()
    report["bundle_path"] = bundle_path

    # 2. Prepare ~/CutFlow_Studio user working folders
    work_root = os.path.join(os.path.expanduser("~"), "CutFlow_Studio")
    for sub in ("Master_Templates", "Presets", "State_Cache", "Temp", "Custom_LUTs"):
        p = os.path.join(work_root, sub)
        os.makedirs(p, exist_ok=True)
        report["runtime_dirs"].append(p)

    spec_json = os.path.join(ROOT_DIR, "assets", "master_templates", "TEMPLATE_SPECS.json")
    if os.path.exists(spec_json):
        try_copy_file(spec_json, os.path.join(work_root, "Master_Templates"))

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

    # 4. Pre-bake CutFlow_System 12-Node Color Transforms & CutFlow_Dynamic folder
    sys_lut_dir = os.path.join(paths["lut_root"], "CutFlow_System")
    dyn_lut_dir = os.path.join(paths["lut_root"], "CutFlow_Dynamic")
    try:
        os.makedirs(dyn_lut_dir, exist_ok=True)
        sys_luts = build_all_system_luts(sys_lut_dir)
        report["installed_system_luts"] = len(sys_luts)
        print(f"[SYSLUT OK] Pre-baked {len(sys_luts)} CST/FX 12-Node System LUTs -> {sys_lut_dir}")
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

    # 6. Install all 13 categories / 101 .cube LUTs from 'LUT CutFlow/'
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

        cat_count = 0
        lut_count = 0
        for cat_name in sorted(os.listdir(lut_src_root)):
            src_cat = os.path.join(lut_src_root, cat_name)
            if not os.path.isdir(src_cat):
                continue
            dst_cat = os.path.join(target_lut_root, cat_name)
            os.makedirs(dst_cat, exist_ok=True)
            cat_has_files = False
            for fname in sorted(os.listdir(src_cat)):
                if fname.lower().endswith(".cube"):
                    shutil.copy2(os.path.join(src_cat, fname), os.path.join(dst_cat, fname))
                    lut_count += 1
                    cat_has_files = True
            if cat_has_files:
                cat_count += 1

        report["installed_lut_categories"] = cat_count
        report["installed_lut_files"] = lut_count
        report["installed_lut_target"] = target_lut_root
        print(f"[LUT OK]    Synced {lut_count} .cube LUTs across {cat_count} categories -> {target_lut_root}")

    # 7. Check numpy & pillow dependencies for Copy Preset
    for pkg, import_name in (("numpy", "numpy"), ("pillow", "PIL")):
        try:
            mod = __import__(import_name)
            ver = getattr(mod, "__version__", "installed")
            report["dependencies"][pkg] = f"OK ({ver})"
        except ImportError:
            report["dependencies"][pkg] = "MISSING"
            report["warnings"].append(
                f"Python package '{pkg}' belum terpasang di {sys.executable}. "
                f"Jalankan: \"{sys.executable}\" -m pip install numpy pillow"
            )

    manifest_path = os.path.join(ROOT_DIR, "dist", "install_report.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("-" * 76)
    print(f" Python      : {report['python_executable']} (v{report['python_version']})")
    print(f" Dependencies: numpy={report['dependencies'].get('numpy')}, pillow={report['dependencies'].get('pillow')}")
    print(f" Scripts     : {len(report['installed_scripts'])} location(s)")
    print(f" System LUTs : {report['installed_system_luts']} CST/FX base LUTs installed")
    print(f" DCTL Shaders: {len(report['installed_dctls'])}/3 installed")
    print(f" Built-in LUT: {report['installed_lut_files']} files ({report['installed_lut_categories']} categories)")
    print(f" Work Folder : {work_root}")
    if report["warnings"]:
        print(" Warnings:")
        for w in report["warnings"]:
            print(f"   ! {w}")
    print("=" * 76)
    return report


if __name__ == "__main__":
    run_installation()
