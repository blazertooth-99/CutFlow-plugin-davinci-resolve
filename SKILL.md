# CutFlow Studio — Engineering & DaVinci Resolve 21 Knowledge Base (`SKILL.md`)

> Workspace auto-discovered copy: [`.agents/skills/cutflow-davinci-resolve/SKILL.md`](.agents/skills/cutflow-davinci-resolve/SKILL.md)

This document captures the verified technical architecture, DaVinci Resolve `21.0.4+` internals, native `.drx` protobuf encodings, Qt 5.15 UIA constraints, and UI conventions learned across `v1.0.0` -> `v1.4.0`.

---

## 1. DaVinci Resolve 21 `Photo Album` vs `Timeline` Architecture

1. **`Sm2MpPhotoAlbumClip` vs `Sm2Timeline` (`Project.db`):**
   - Standard **Video Timelines** live in `Sm2Timeline` and are returned by `project.GetTimelineCount()`, `project.GetTimelineByIndex(i)`, and `project.GetCurrentTimeline()`.
   - Native **Photo Albums** live in `Sm2MpMedia` (`DbType = 'Sm2MpPhotoAlbumClip'`) owning an internal `Sm2Sequence` directly, with **no row** in `Sm2Timeline`.
   - Consequently, in DaVinci Resolve `21.0.4.0005`, `project.GetCurrentTimeline()` returns `None` when only a Photo Album exists, OR returns a background `Timeline 1` (`Sm2Timeline`) even while `Photo Album 1` is actively open on the Color Page!
2. **Plan B Workflow & `davinci_resolve.log` Ground-Truth Detection:**
   - Per the **Plan B** architecture (`v1.4.0`), users create Photo Albums or Timelines manually in DaVinci Resolve's Media Pool (the in-plugin Add Photo Album / Add Timeline bar was removed).
   - Resolve writes `SyManager.Signals | INFO | <timestamp> | Current sequence (<SequenceName>) is changed` to `davinci_resolve.log` immediately whenever the active sequence changes.
   - `detect_active_sequence_from_resolve_log()` reads the last `96 KB` of `davinci_resolve.log` (`< 0.3 ms`, cached by `(mtime_ns, size)`) and cross-references `<SequenceName>` against `list_existing_photo_album_names(project)` and `_get_all_sm2timeline_names(project)` so Photo Albums and Timelines are never confused.

---

## 2. Grading `Photo Albums` vs `Timelines`

- **Video Timeline (`Sm2Timeline`):** Uses direct Resolve Python API (`graph.ApplyGradeFromDRX()`, `clip.SetCDL()`, `graph.SetLUT()`, `graph.SetNodeEnabled()`) routed dynamically through the active Node Template's `roles` map.
- **Photo Album (`PhotoAlbumVirtualClipProxy`):**
  1. Compiles a **full-state `.drx`** (`bake_full_state=True`) + companion `96x54` `<stem>.png` thumbnail containing the chosen Node Template (`8`, `12`, `14`, or `20` nodes), `F6` Node Labels, ResolveFX `CST IN`/`CST OUT`/FX, **baked Primary CDL**, and **baked 3D `.cube` LUT paths**.
  2. Imports the `.drx` via `project.GetGallery()` into Gallery Still Album `"CutFlow Live"` as Still `#1` (`"CutFlow_Live_Grade"`).
  3. Applies the Still on the Color Page (`apply_drx_via_gallery_to_photo_album`), caching the verified Still `#1` offset for `< 45 ms` middle-click live updates and supporting `Clips` strip `Ctrl+A` for **Batch Apply to All Photos**.

---

## 3. Qt 5.15 (`qwindows.dll`) Windows UI Automation Constraints

- **`UIA_AutomationIdPropertyId` (`30011`) is NOT implemented** in Resolve `21.0.4`'s `platforms\qwindows.dll` (`0` occurrences in binary). Always match elements using **`UIA_NamePropertyId` (`30005`)**, **`UIA_ControlTypePropertyId` (`30003`)**, and bounding rectangles.
- **Never send `VK_ESCAPE` (`0x1B`)** (triggers `QDialog::reject()` on Fusion's `UIManager` window and force-closes CutFlow) and **never move CutFlow off-screen (`-3200`)**.

---

## 4. Native Resolve 21 `.drx` Multi-Template Protobuf Specification

| Construct | Field / Encoding | Details |
| :--- | :--- | :--- |
| **Body Compression** | `[0x81] + Zstd Frame` | Hex-encoded inside `<ListMgt::LmVersion><Body>` |
| **Serial Node** | `F7.8 = 44` | `F7.6` = visible Node Label; `F7.9` = corrector blocks + `F9.2 = [3,4,5,6,18]` |
| **Parallel Mixer** | `F7.8 = 68` | `F7.9 = b""`; multi-input edges in `F1.8` set `field 4 = pin_idx` (`0, 1, 2`) |
| **Compound Node** | `F7.8 = 126` | `F7.11` = nested `F1` subgraph (`SUBJECT MASK -> BG MASK`) |
| **Primary CDL (`ct=1`)** | `0x06000005` / `18..1A` / `1D..1F` | `f32`: Saturation (`sat/50`), Offset RGB (`0.0`), Slope RGB (`1.0`) |
| **3D `.cube` LUT (`ct=1`)** | `0x860000A0=6` + `0x860000A1` | Relative path from Resolve `Support/LUT` root |
| **ResolveFX Binding** | `F7.10` (`0xC000005E`) | Must equal `OfxImageEffectContextFilter_<clipVerUuid>_<nodeId>` |

---

## 5. Multi-Level Node Grade Templates & UI Standards (`v1.4.0`)

1. **4 Node Grade Templates (`NODE_GRADE_TEMPLATES`):**
   - `Simple Grade (8 Nodes - Beginner)`: `CST IN -> WHITE BALANCE -> EXPOSURE -> CONTRAST -> SATURATION -> SHADOW -> CST OUT -> LUT`
   - `Standard Grade (12 Nodes - Balanced)`: 12-node DWG pipeline with `DENOISE`, `HALATION`, `GLOW`, `HSL`, `SHADOW / TONE`, `CST OUT`, `LUT`
   - `Masking Grade (14 Nodes - Intermediate)`: Adds `COLOR CORR`, `VIGNETTE`, Compound `MASKING` node, and `BLUR`
   - `Effect PowerGrade (20 Nodes - Pro Parallel)`: Full FigJam `Power Grade CutFlow` layout with Compound `MASKING` + Parallel FX Mixer 1 (`HALATION / GLOW / ANY EFFECT`) + Parallel Optics Mixer 2 (`VIGNETTE / RADIAL BLUR / LENS BLUR`) + `CST OUT -> LUT`
2. **UI & Asset Rules:**
   - **100% English UI**, Teal **`#00dbc2`** primary accent (`#0B1413` dark ink, `10.5:1` AAA contrast), zero `"CopyCat"` text, 2-line unclipped footer (`MinimumSize: [0, 44]`).
   - **36 Categories / 244 Built-in LUTs (`Lancea_*.cube`)** preserved intact in `LUT CutFlow/` and synced to `Support/LUT/CutFlow/`.
