# CutFlow Studio - Feature & Update Tracker

Feature implementation matrix for **CutFlow Studio** up to **`v1.4.0`**.

---

## Status Legend
- `[x]` **Implemented (`v1.4.0`)** — Built in repository, bundled in `dist/CutFlow_Panel.py`, verified by automated tests & `fuscript.exe`, and installed into DaVinci Resolve 21 Studio
- `[ ]` **Planned (`v1.5.0+`)** — Scheduled for future iterations

---

## 1. Plan B Sequence Detection & Multi-Level PowerGrade `.drx` Engine (`v1.4.0`)
- [x] **Plan B Clean Header (`v1.4.0`):** Removed ONLY the in-plugin Add Photo Album / Add Timeline creation bar (`CmbSyncTarget`, `EdtAlbumName`, `BtnSyncMedia`); users create Photo Albums or Timelines manually in DaVinci Resolve's Media Pool
- [x] **Ground-Truth `Photo Album` vs `Timeline` Detection (`v1.4.0`):** `detect_active_sequence_from_resolve_log()` (`Current sequence (<Name>) is changed`) + `list_existing_photo_album_names()` (`Sm2MpPhotoAlbumClip`) + `_get_all_sm2timeline_names()` (`Sm2Timeline`) ensures active Photo Albums are never confused with background Timelines
- [x] **Full Photo Album Grading via Color Page Gallery (`v1.4.0`):** `PhotoAlbumVirtualClipProxy` + full-state `.drx` baking (Primary CDL + 3D `.cube` LUTs + companion `96x54` `.png` thumbnail) + `Project.GetGallery()` (`CutFlow Live` Still Album) + Qt5-safe Color Page `Apply Grade` (single photo, `< 45ms` calibrated middle-click live updates, and `Ctrl+A` Batch Apply to All Photos)
- [x] **4 Selectable Node Grade / PowerGrade Templates (`v1.4.0`):**
  - `Simple Grade (8 Nodes - Beginner)`
  - `Standard Grade (12 Nodes - Balanced)`
  - `Masking Grade (14 Nodes - Intermediate)` with native Compound `MASKING` Node (`F7.8 = 126`)
  - `Effect PowerGrade (20 Nodes - Pro Parallel)` with Compound `MASKING` Node + Dual Parallel Node Mixers (`F7.8 = 68`) for `HALATION / GLOW / ANY EFFECT` and `VIGNETTE / RADIAL BLUR / LENS BLUR`
- [x] **Automatic `CutFlow PowerGrades` Gallery Sync (`v1.4.0`):** Populates all 4 PowerGrade templates inside DaVinci Resolve's Gallery for instant drag-and-drop reuse
- [x] **Native ResolveFX `CST IN` & `CST OUT` + Visible `F6` Node Labels (`v1.3.0` - `v1.4.0`):** Keyed OpenFX binding (`OfxImageEffectContextFilter_<clipVerUuid>_<nodeId>`) across 10 camera profiles and 3 delivery output spaces

## 2. Signature Teal (`#00dbc2`) English Darkroom Console UI (`v1.4.0`)
- [x] **100% English Interface (`v1.4.0`):** All tabs (`Setup`, `Primary`, `Color & FX`, `LUT`, `Batch`), dropdowns, tooltips, status alerts, and diagnostics translated to beginner-friendly English
- [x] **Signature Teal `#00dbc2` Accent Palette (`v1.4.0`):** Primary buttons, selected tabs, slider fill, and focus borders accented in `#00dbc2` with `#0B1413` dark ink (`10.5:1` WCAG AAA contrast) on neutral darkroom charcoal `#16171A` / `#202227`
- [x] **`"CopyCat"` Branding Removed (`v1.4.0`):** Replaced with `"2. Match Reference Color (Copy Preset)"` and `"Reference Match : READY"`
- [x] **Unclipped 2-Line Status Footer (`v1.4.0`):** `LblAlertBanner` upgraded to `MinimumSize: [0, 44]`, `MaximumSize: [16777215, 52]`, `WordWrap: True` inside a `424 x 480 px` console window
- [x] **Dynamic Multi-Template Controls (`v1.4.0`):** Every slider, lock checkbox, `Before/After`, `60fps: OFF/ON`, and FX toggle (`Denoise`, `Halation`, `Glow`, `Vignette`, `Blur`) dynamically routes to the active 8/12/14/20-Node template's role map

## 3. DWG Pipeline-Aware Reference Color Match Engine
- [x] External reference image picker (`JPG`, `JPEG`, `PNG`)
- [x] **Clean Base Frame Capture (Timeline + Photo Album):** Temporarily bypasses grading nodes (keeping `CST IN` & `CST OUT` active) before `ExportCurrentFrameAsStill()`
- [x] **Exact Vectorized DWG Forward Simulator + Monotonic PCHIP Filmic Residual:** Decomposes reference look into editable Primary, 8-Color HSL, 4-Zone Shadow/Tone, and 33x33x33 `.cube` Residual / Closest Built-in LUT Match + 1-click `Restore`

## 4. 36-Category / 244-LUT Library, Custom LUT Baker & DCTL Shaders (`v1.4.0`)
- [x] **36 Categories / 244 Built-in `.cube` LUTs (`v1.4.0`):** Indexes and installs all 244 `Lancea_*.cube` files across 36 film & creative categories with fast 64-patch Oklab matching (`lut_fingerprints_v4.json`)
- [x] **1-Click Custom LUT Baker (`Save LUT`):** Bakes active grade into standardized `CutFlow_YourName.cube` inside `My Custom LUTs` (`99_Custom_CutFlow`)
- [x] **3 Custom DWG DCTL Shaders:** `CutFlow_07_Halation_DWG.dctl`, `CutFlow_09_HSL_8Ch_DWG.dctl`, `CutFlow_10_Tone_DWG.dctl`

## 5. Engineering Skill, Tooling & Deployment (`v1.4.0`)
- [x] **`SKILL.md` Knowledge Base (`v1.4.0`):** Created both `.agents/skills/cutflow-davinci-resolve/SKILL.md` and root `SKILL.md`
- [x] Single-File Bundler (`tools/build_single_file.py`) & Cross-Platform Resolve 21 Installer (`tools/install_resolve21.py` / `.ps1`)

## 6. Future Backlog (`v1.5.0+`)
- [ ] Bidirectional `.drx` protobuf reader to import manual Resolve Color Wheel offsets back into UI sliders
- [ ] Automated Fusion Macro generator for animated *Before / After Split Wipe* exports
