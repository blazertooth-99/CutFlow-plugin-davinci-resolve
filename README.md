# CutFlow Studio v1.4.0 — Multi-Template PowerGrades, Automatic CST, Reference Color Match & 244 LUTs for DaVinci Resolve 21 Studio

**CutFlow Studio** is a compact, beginner-friendly color grading console, multi-level **PowerGrade Node Builder**, and **Reference Color Matcher** for **DaVinci Resolve 21 Studio** (Windows & macOS), supporting both **Video Timelines** and manually created **Photo Albums** on the Color Page.

With **1 click**, CutFlow builds clean, clearly labeled **DaVinci Wide Gamut (DWG)** node graphs (from an **8-Node Beginner** layout up to a **20-Node Parallel Effect PowerGrade** with Compound Masking & Dual Parallel Mixers) complete with native **ResolveFX `Color Space Transform` (`CST IN` & `CST OUT`)** inside a focused **`424 x 480 px`** darkroom console accented in signature Teal (`#00dbc2`).

---

## Key Features in CutFlow Studio `v1.4.0`

1. **4 Selectable Node Grade / PowerGrade Templates (Beginner -> Pro Parallel):**
   - **`Simple Grade (8 Nodes - Beginner)`:** Essential clean pipeline (`CST IN -> WHITE BALANCE -> EXPOSURE -> CONTRAST -> SATURATION -> SHADOW -> CST OUT -> LUT`).
   - **`Standard Grade (12 Nodes - Balanced)`:** Balanced DWG pipeline adding `DENOISE`, `HALATION`, `GLOW`, `8-Color HSL`, and `4-Zone SHADOW / TONE`.
   - **`Masking Grade (14 Nodes - Intermediate)`:** Adds `COLOR CORR`, `VIGNETTE`, a native **Compound `MASKING` Node** (`SUBJECT MASK -> BG MASK`), and `BLUR`.
   - **`Effect PowerGrade (20 Nodes - Pro Parallel)`:** Full studio PowerGrade topology featuring a **Compound `MASKING` Node** feeding **Parallel FX Mixer 1** (`HALATION` / `GLOW` / `ANY EFFECT`) and **Parallel Optics Mixer 2** (`VIGNETTE` / `RADIAL BLUR` / `LENS BLUR`) into `CST OUT -> LUT`.
   - Automatically syncs all 4 templates into Resolve's **`CutFlow PowerGrades`** Gallery album for drag-and-drop reuse anytime.
2. **Plan B Seamless `Photo Album` & `Video Timeline` Detection:**
   - Create your **Photo Album** or **Timeline** manually in DaVinci Resolve's Media Pool, switch to the **Color Page**, and open CutFlow.
   - CutFlow automatically detects whether your active sequence on screen is a **`Photo Album`** (`Sm2MpPhotoAlbumClip`) or a **`Timeline`** (`Sm2Timeline`) and applies full labeled node grades, live sliders, Reference Color Match, and **Batch Apply to All** cleanly to both!
3. **Match Reference Color (Copy Preset) + `Before/After` & `Restore`:**
   - Extract the look of any reference image (`JPG / JPEG / PNG`) into editable **Primary**, **Shadow/Tone**, **8-Color HSL**, and **3D Residual / Matched LUT** nodes.
   - Includes a live **`Before/After`** toggle (keeps `CST IN` & `CST OUT` active so LOG/camera footage stays normalized) and 1-click **`Restore`**.
4. **244 Built-in `.cube` Film & Creative LUTs Across 36 Categories + Custom LUT Baker:**
   - Ships with **244 curated `.cube` LUTs** organized across **36 themed categories** (*Kodachrome 64*, *Kodak Portra 160/400/800*, *Fujifilm Simulations*, *Lancea Signature*, *Dazzcam Inspired*, *Digicam Y2K*, *Hollywood Blockbuster*, *Cinematic Viral*, *Lightroom Aesthetic*, and more).
   - Bake any manual or Reference-Matched grade into a standalone 33x33x33 **`CutFlow_YourName.cube`** LUT in 1 click.
5. **Refined English Darkroom UI with Signature Teal (`#00dbc2`):**
   - Full English interface, WCAG 2.2 AAA measured contrast (`10.5:1` dark ink on `#00dbc2`), and an unclipped 2-line semantic status footer.

---

## System Requirements

- **DaVinci Resolve 21 Studio** (Windows 10/11 or macOS, official Blackmagic Design installer — non-App Store).
- **Python 3.10+** with `numpy` and `pillow` (`python -m pip install numpy pillow`).

---

## Quick Installation

### Windows (PowerShell)
```powershell
git clone https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve.git
cd CutFlow
python -m pip install numpy pillow
powershell -ExecutionPolicy Bypass -File ".\tools\install_resolve21.ps1"
```

### macOS / Cross-Platform (Terminal)
```bash
git clone https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve.git
cd CutFlow
python3 -m pip install numpy pillow
python3 tools/install_resolve21.py
```

---

## Quick-Start Workflow (Plan B)

1. **Create Your Sequence in DaVinci Resolve:**
   - Import your photos or video clips into Resolve's **Media Pool**, right-click your selected items, and choose **`Create New Photo Album Using Selected Clips...`** (for photos) or **`Create New Timeline Using Selected Clips...`** (for video).
2. **Open on Color Page & Launch CutFlow:**
   - Switch to the **Color Page** and open **Workspace -> Scripts -> Utility -> `CutFlow_Panel`** (or **Scripts -> Color -> `CutFlow_Panel`**).
3. **Apply a Labeled Node Grade Template:**
   - In Tab **`Setup`**, select your **`Template`** (8, 12, 14, or 20-Node PowerGrade), **`Camera`**, and **`Output`**, then click **`Apply Node Template + CST`**.
4. **Grade, Match Reference, Audition 244 LUTs & Batch Sync:**
   - Match a reference image in **`Setup`**, fine-tune **`Primary`** & **`Color & FX`**, browse **36 categories / 244 LUTs** in **`LUT`**, and copy your grade across all photos/clips in **`Batch`**.

---

## Documentation Index

- [CHANGELOG.md](./CHANGELOG.md) — Full version history (`v1.0.0` through `v1.4.0`)
- [INSTALLATION_GUIDE.md](./INSTALLATION_GUIDE.md) — Step-by-step setup & node template guide
- [Architecture.md](./Architecture.md) — Multi-template DWG pipeline, Photo Album Gallery driver & `.drx` protobuf spec
- [DESIGN.md](./DESIGN.md) — Teal `#00dbc2` Darkroom UI tokens & WCAG 2.2 contrast measurements
- [SKILL.md](./SKILL.md) — DaVinci Resolve 21 engineering learnings & AI agent reference
- [FEATURE_TRACKER.md](./FEATURE_TRACKER.md) & [BUILD_LOG.md](./BUILD_LOG.md) — Feature matrix & build verification logs
