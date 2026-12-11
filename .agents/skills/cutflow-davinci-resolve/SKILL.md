---
name: cutflow-davinci-resolve
description: Domain knowledge and engineering reference for developing, debugging, and extending CutFlow Studio for DaVinci Resolve 21 Studio (Photo Albums vs Timelines, native Zstd/Protobuf .drx PowerGrade generation, Qt 5.15 Windows UIA rules, Fusion UIManager Teal QSS, and DWG color science).
---

# CutFlow Studio — DaVinci Resolve 21 Engineering Skill (`SKILL.md`)

Use this skill whenever working on **CutFlow Studio** (`d:\Mini Project\CutFlow`) or debugging DaVinci Resolve 21 Studio Python scripting, Photo Album grading, `.drx` PowerGrade generation, or Fusion `UIManager` UI panels.

---

## 1. DaVinci Resolve 21 `Photo Album` vs `Timeline` Architecture (Critical!)

1. **Internal Database Representation (`Project.db`):**
   - **`Timeline` (`Sm2Timeline` / `Sm2MpTimelineClip`):** Stored in the `Sm2Timeline` table and exposed through `project.GetTimelineCount()`, `project.GetTimelineByIndex(1..N)`, and `project.GetCurrentTimeline()`.
   - **`Photo Album` (`Sm2MpPhotoAlbumClip`):** Stored in `Sm2MpMedia` with `DbType = 'Sm2MpPhotoAlbumClip'` owning an internal `Sm2Sequence` directly — with **zero** row in `Sm2Timeline`!
2. **`project.GetCurrentTimeline()` Limitation in Resolve `21.0.4.0005`:**
   - If **no** `Sm2Timeline` exists in the project, `project.GetCurrentTimeline()` returns **`None`** even while `Photo Album 1` is open on the Color Page or Photo Page.
   - If a `Timeline 1` (`Sm2Timeline`) **does** exist in the project and the user opens `Photo Album 1`, `project.GetCurrentTimeline()` **still returns `Timeline 1`**! Calling `project.GetCurrentTimeline().GetCurrentVideoItem().GetNodeGraph().ApplyGradeFromDRX(...)` grades `Timeline 1` in the background while `Photo Album 1` on screen remains untouched.
3. **Plan B Workflow & Ground-Truth Active Sequence Detection:**
   - CutFlow **does not** create Photo Albums or Timelines from inside the plugin UI (the old Header Row 2 creator bar was removed in `v1.4.0` per Plan B). Users create Photo Albums or Timelines manually in Resolve's Media Pool.
   - Every time the user switches or opens a sequence in Resolve, Resolve flushes `SyManager.Signals | INFO | <ts> | Current sequence (<Name>) is changed` to `davinci_resolve.log` (Windows: `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\logs\davinci_resolve.log`; macOS: `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/logs/davinci_resolve.log`).
   - `detect_active_sequence_from_resolve_log()` reads the last `96 KB` of `davinci_resolve.log` (`< 0.3 ms`, cached by `(mtime_ns, size)`) and cross-references `<Name>` against `list_existing_photo_album_names(project)` and `_get_all_sm2timeline_names(project)` to distinguish active **Photo Albums** from **Timelines** with 100% accuracy.

---

## 2. Applying Full Node Grades to `Photo Albums` vs `Timelines`

- **When Active Target is a `Timeline` (`Sm2Timeline`):**
  - Use direct Resolve Scripting API on `clip = timeline.GetCurrentVideoItem()` and `graph = clip.GetNodeGraph()`:
    - `graph.ApplyGradeFromDRX(drx_path, 0)`
    - `clip.SetCDL({"NodeIndex": str(idx), "Slope": ..., "Offset": ..., "Power": ..., "Saturation": ...})`
    - `graph.SetLUT(idx, rel_path)` and `graph.SetNodeEnabled(idx, bool_flag)`
- **When Active Target is a `Photo Album` (`PhotoAlbumVirtualClipProxy`):**
  - Compile a **full-state `.drx`** (`bake_full_state=True`) embedding the selected Node Grade Template (`8`, `12`, `14`, or `20` nodes), Node Labels, ResolveFX `CST IN`/`CST OUT`, **baked Primary CDL**, and **baked 3D `.cube` LUT paths** (plus a companion `96x54` `<stem>.png` thumbnail so Gallery `ImportStills()` never logs `Failed to read image file`).
  - Stage the `.drx` via `project.GetGallery()` (which works on `Project`, independent of `GetCurrentTimeline()`!) inside Gallery Still Album `"CutFlow Live"` as Still `#1` (`"CutFlow_Live_Grade"`).
  - Trigger **`Apply Grade`** on the Color Page (`photo_album_driver.apply_drx_via_gallery_to_photo_album`), using calibrated middle-click (`< 45 ms`) for live slider updates and `Clips` strip `Ctrl+A` + `Apply Grade` for **Batch Apply to All Photos**.
  - For **Reference Color Match** on a Photo Album: temporarily apply CST-only `.drx` (`bypass_grade=True`), capture the clean base frame via `project.ExportCurrentFrameAsStill(png_path)`, solve parameters in `decompose_reference_to_12nodes()`, and apply the full-state `.drx`.

---

## 3. Windows Qt 5.15 (`qwindows.dll`) UI Automation Rules

1. **NEVER query `UIA_AutomationIdPropertyId` (`30011`):**
   - Binary inspection of DaVinci Resolve `21.0.4.0005`'s `platforms\qwindows.dll` confirmed `UIA_AutomationIdPropertyId` (`30011` / `0x753B`) has **zero** implementation in Qt 5.15's `QWindowsUiaMainProvider`. Queries by `AutomationId` always return empty!
   - **ONLY** use supported Qt 5.15 UIA properties & patterns:
     - `UIA_NamePropertyId` (`30005`) — e.g. `"Gallery"`, `"Clips"`, `"Stills"`, `"CutFlow Live"`, `"Apply Grade"`
     - `UIA_ControlTypePropertyId` (`30003`) — `Button` (`50000`), `Menu` (`50009`), `MenuItem` (`50011`), etc.
     - `UIA_BoundingRectangle`, `InvokePattern` (`10000`), `ValuePattern` (`10002`), `SelectionItemPattern` (`10010`).
2. **NEVER send `VK_ESCAPE` (`0x1B`) or move `CutFlow Studio` off-screen (`-3200`):**
   - Fusion's `UIManager` window is a `QDialog`; sending `VK_ESCAPE` triggers `QDialog::reject()` and force-closes the plugin! Dismiss popup `QMenu` widgets by clicking an inert header area instead.

---

## 4. Native DaVinci Resolve 21 `.drx` Zstd + Protobuf Specification

Every `.drx` `<Body>` in `<Gallery::GyStill>` is hex-encoded `[0x81] + [Zstandard frame]` wrapping protobuf `root_f1 + root_f3`:
- **Node Types (`F7.8` varint):**
  - `44` = Standard Serial Corrector Node (`F7.6` = visible Node Label string; `F7.9` = corrector blocks + `_pb_bytes(2, bytes([3, 4, 5, 6, 18]))`).
  - `68` = Parallel Node Mixer (`F7.9 = b""`; multiple upstream branches connect in `F1.8` using field `4` = `pin_idx` for `pin_idx >= 1`).
  - `126` = Compound Node (`F7.11` = nested `F1`-format subgraph container with internal nodes, connections, and input/output pins).
- **Verified Primary `corrector_type = 1` Tags (from `Project.db`):**
  - `0x06000005` (`f32`): Saturation multiplier (`1.0` = UI `50.0`)
  - `0x06000018`, `0x06000019`, `0x0600001A` (`f32`): Offset / Lift R, G, B (`0.0` neutral)
  - `0x0600001D`, `0x0600001E`, `0x0600001F` (`f32`): Slope / Gain R, G, B (`1.0` neutral)
  - `0x860000A0` (`varint = 6`) + `0x860000A1` (`str = rel_lut_path`): 3D `.cube` LUT relative to `RESOLVE_LUT_ROOT`
- **Verified ResolveFX OpenFX Plugin IDs (`OfxImageEffectContextFilter_<clipVerUuid>_<nodeId>`):**
  - `com.blackmagicdesign.resolvefx.colorspacetransformv2` (`1.4`)
  - `com.blackmagicdesign.resolvefx.halationplugin` (`3.2`)
  - `com.blackmagicdesign.resolvefx.glow` (`3.2`)
  - `com.blackmagicdesign.resolvefx.vignette` (`1.2`)
  - `com.blackmagicdesign.resolvefx.radialblur` (`1.1`)
  - `com.blackmagicdesign.resolvefx.lensblur` (`2.0`)
  - `com.blackmagicdesign.resolvefx.gaussianblur` (`1.2`)

---

## 5. UI, Color Palette & Asset Conventions (`v1.4.0+`)

- **UI Language:** 100% clear, beginner-friendly **English** across all tabs, dropdowns, tooltips, and status alerts. Never include `"CopyCat"` branding text in UI labels.
- **Accent Color:** Signature CutFlow Teal **`#00dbc2`** with dark ink `#0B1413` (`10.5:1` WCAG AAA contrast) on neutral darkroom charcoal `#16171A` / `#202227`.
- **Footer Banner Height:** `LblAlertBanner` must keep `MinimumSize: [0, 44]` and `WordWrap: True` so 2-line status messages never clip.
- **LUT Collection:** Preserve the user's **36 categories / 244 `Lancea_*.cube` files** in `LUT CutFlow/` without renaming their filenames; user-saved custom LUTs use `CutFlow_xxxxxx.cube` in `99_Custom_CutFlow` (`My Custom LUTs`).
- **Build & Runtime Testing:** Bundle via `tools/build_single_file.py` -> `dist/CutFlow_Panel.py`, verify syntax/imports under both Python 3 (`C:\Users\Lancea\AppData\Local\Python\pythoncore-3.15-64\python.exe`) and Resolve's `X:\Davinci Resolve\fuscript.exe -l py3`, and deploy via `tools/install_resolve21.py`.
