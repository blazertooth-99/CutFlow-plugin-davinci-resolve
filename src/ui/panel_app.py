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

from ..core.constants import (
    PLUGIN_NAME,
    PLUGIN_VERSION,
    TOTAL_PIPELINE_NODES,
    NODE_LUT,
    HSL_CHANNELS,
    SYNC_TARGET_MODES,
    PARAM_SPECS,
    MASTER_TEMPLATES,
    CAMERA_INPUT_PROFILES,
    PRESETS_DIR,
    TEMP_DIR,
    INSTALLED_CUTFLOW_COPY_DIR,
    format_cutflow_lut_filename,
    make_default_clip_state,
    make_default_hsl_dict,
    resolve_camera_label,
    resolve_template_info,
    resolve_template_label,
    ensure_runtime_dirs,
)
from ..core.lut_catalog import LutCatalog
from ..core.resolve_bridge import ResolveBridge, acquire_resolve_context, sanitize_filename
from ..color_engine.copy_param_solver import (
    HAS_IMAGE_DEPS,
    bake_full_grade_to_cutflow_cube,
    decompose_reference_to_12nodes,
)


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
