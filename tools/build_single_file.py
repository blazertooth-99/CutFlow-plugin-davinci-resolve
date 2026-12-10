#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.3.1 - Single-File Plugin Bundler
Combines modular src/* modules into dist/CutFlow_Panel.py and validates AST syntax
so deployment into DaVinci Resolve 21 Studio's Scripts folder requires zero sys.path hacks.
"""

import os
import re
import ast
from datetime import datetime

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST_DIR = os.path.join(ROOT_DIR, "dist")
OUT_FILE = os.path.join(DIST_DIR, "CutFlow_Panel.py")

MODULE_ORDER = [
    os.path.join(ROOT_DIR, "src", "core", "constants.py"),
    os.path.join(ROOT_DIR, "src", "core", "lut_catalog.py"),
    os.path.join(ROOT_DIR, "src", "color_engine", "system_luts.py"),
    os.path.join(ROOT_DIR, "src", "color_engine", "drx_builder.py"),
    os.path.join(ROOT_DIR, "src", "color_engine", "copy_param_solver.py"),
    os.path.join(ROOT_DIR, "src", "core", "photo_album_driver.py"),
    os.path.join(ROOT_DIR, "src", "core", "resolve_bridge.py"),
    os.path.join(ROOT_DIR, "src", "ui", "panel_app.py"),
]

REL_IMPORT_PATTERN = re.compile(
    r"^\s*from\s+\.+[A-Za-z0-9_.]*\s+import\s+\([^)]*\)|^\s*from\s+\.+[A-Za-z0-9_.]*\s+import\s+[^\n]+",
    re.MULTILINE | re.DOTALL,
)


def strip_relative_imports(source_text):
    return REL_IMPORT_PATTERN.sub("# [Bundled internal import omitted]", source_text)


def build_bundle():
    os.makedirs(DIST_DIR, exist_ok=True)
    header = f'''#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
================================================================================
CutFlow Studio v1.3.1 - All-in-One 12-Node CST, Native Photo Album & CopyCat Preset
Target Host : DaVinci Resolve 21 Studio (Photo Page & Color Page, Non-App Store)
Generated   : {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Repository  : https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve
================================================================================
"""
'''
    sections = [header]
    for mod_path in MODULE_ORDER:
        rel_name = os.path.relpath(mod_path, ROOT_DIR).replace("\\", "/")
        with open(mod_path, "r", encoding="utf-8") as f:
            raw = f.read()
        body = strip_relative_imports(raw)
        sections.append(f"\n# {'=' * 78}\n# MODULE: {rel_name}\n# {'=' * 78}\n{body}\n")

    footer = """
# ==============================================================================
# ENTRY POINT (AUTO-LAUNCH INSIDE DAVINCI RESOLVE WORKSPACE -> SCRIPTS)
# ==============================================================================
if __name__ == "__main__":
    launch_cutflow_panel()
else:
    launch_cutflow_panel()
"""
    sections.append(footer)
    full_code = "\n".join(sections)

    ast.parse(full_code, filename="CutFlow_Panel.py")

    with open(OUT_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write(full_code)

    print(f"[BUILD OK] Bundled {len(MODULE_ORDER)} modules -> {OUT_FILE} ({len(full_code):,} bytes)")
    return OUT_FILE


if __name__ == "__main__":
    build_bundle()
