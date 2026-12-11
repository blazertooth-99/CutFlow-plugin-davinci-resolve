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

from ..core.constants import (
    CAMERA_INPUT_PROFILES,
    DEFAULT_NODE_TEMPLATE_LABEL,
    HSL_CHANNELS,
    INSTALLED_CUTFLOW_COPY_DIR,
    MASTER_TEMPLATES,
    NODE_GRADE_TEMPLATES,
    PARAM_SPECS,
    PLUGIN_NAME,
    PLUGIN_VERSION,
    PRESETS_DIR,
    TEAL_ACCENT_HEX,
    TEMP_DIR,
    ensure_runtime_dirs,
    format_cutflow_lut_filename,
    make_default_clip_state,
    make_default_hsl_dict,
    resolve_camera_label,
    resolve_node_template_info,
    resolve_node_template_label,
    resolve_template_info,
    resolve_template_label,
)
from ..core.lut_catalog import LutCatalog
from ..core.resolve_bridge import ResolveBridge, acquire_resolve_context, sanitize_filename
from ..color_engine.copy_param_solver import (
    HAS_IMAGE_DEPS,
    bake_full_grade_to_cutflow_cube,
    decompose_reference_to_12nodes,
)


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
