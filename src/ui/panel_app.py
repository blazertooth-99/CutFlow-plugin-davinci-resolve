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

from ..core.constants import (
    PLUGIN_NAME,
    PLUGIN_VERSION,
    TOTAL_PIPELINE_NODES,
    HSL_CHANNELS,
    SYNC_TARGET_MODES,
    PARAM_SPECS,
    MASTER_TEMPLATES,
    CAMERA_INPUT_PROFILES,
    MASTER_TEMPLATES_DIR,
    PRESETS_DIR,
    TEMP_DIR,
    INSTALLED_CUTFLOW_COPY_DIR,
    INSTALLED_CUTFLOW_SYSTEM_LUT_DIR,
    INSTALLED_CUTFLOW_DCTL_DIR,
    make_default_clip_state,
    make_default_hsl_dict,
    resolve_template_info,
    ensure_runtime_dirs,
)
from ..core.lut_catalog import LutCatalog
from ..core.resolve_bridge import ResolveBridge, acquire_resolve_context, sanitize_filename
from ..color_engine.copy_param_solver import HAS_IMAGE_DEPS, decompose_reference_to_12nodes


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
