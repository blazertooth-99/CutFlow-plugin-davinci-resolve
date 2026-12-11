# CutFlow Studio v1.4.0 — Installation & User Guide (DaVinci Resolve 21 Studio)

---

## 1. Quick Installation (Windows & macOS)

### Windows (PowerShell)
```powershell
powershell -ExecutionPolicy Bypass -File ".\tools\install_resolve21.ps1"
```

### Cross-Platform (Windows / macOS via Python 3)
```bash
python -m pip install numpy pillow
python tools/install_resolve21.py
```

The `v1.4.0` installer automatically sets up:
- **CutFlow Plugin Script (`v1.4.0`):** `Workspace -> Scripts -> Utility -> CutFlow_Panel` and `Scripts -> Color -> CutFlow_Panel`.
- **4 Multi-Level PowerGrade `.drx` Templates + 3 Output CST `.drx` Profiles:** `~/CutFlow_Studio/Master_Templates/` (with companion `.png` thumbnails, automatically synced to Resolve's **`CutFlow PowerGrades`** Gallery album).
- **244 Built-in `.cube` LUTs Across 36 Categories:** `Support/LUT/CutFlow/` (cleans obsolete pre-`v1.4` category folders automatically).
- **11 System Color Science LUTs & 3 DWG DCTL Shaders:** `Support/LUT/CutFlow_System/` and `Support/LUT/CutFlow_DCTL/`.

> **Tip:** If DaVinci Resolve is already running during installation, open **Project Settings -> Color Management -> Lookup Tables -> `Update Lists`** (or restart Resolve once) so all 36 LUT categories appear immediately.

---

## 2. Plan B Workflow: Grading a `Photo Album` or `Video Timeline`

1. **Create Your Sequence Manually in Media Pool:**
   - Import your photos or video clips into DaVinci Resolve's **Media Pool**.
   - Select your photos -> right-click -> **`Create New Photo Album Using Selected Clips...`** (for photo grading), or select your video clips -> right-click -> **`Create New Timeline Using Selected Clips...`** (for video grading).
2. **Switch to the Color Page & Open CutFlow:**
   - Open your Photo Album or Timeline on the **Color Page**, then launch **Workspace -> Scripts -> Utility -> `CutFlow_Panel`**.
   - CutFlow's top bar automatically shows **`Photo Album: <Name>`** or **`Timeline: <ClipName>`** (click **`Refresh`** anytime after switching albums/timelines).
3. **Choose & Apply Your Node Grade Template:**
   - In Tab **`Setup`**, pick one of the 4 **`Template`** layouts:
     - **`Simple Grade (8 Nodes - Beginner)`** — Fast 8-node essential layout.
     - **`Standard Grade (12 Nodes - Balanced)`** — Balanced 12-node DWG pipeline with Denoise, Halation, Glow, 8-Color HSL, and Shadow/Tone.
     - **`Masking Grade (14 Nodes - Intermediate)`** — 14-node layout adding Color Correction, Vignette, a Compound `MASKING` node (`SUBJECT MASK -> BG MASK`), and Blur.
     - **`Effect PowerGrade (20 Nodes - Pro Parallel)`** — Complete studio PowerGrade with Compound `MASKING` + Dual Parallel Mixers (`HALATION / GLOW / ANY EFFECT` and `VIGNETTE / RADIAL BLUR / LENS BLUR`).
   - Pick your **`Camera`** and **`Output`** (`Standard Video (Rec.709)`, `Photo Album / Web (sRGB)`, or `Analog Film`), then click **`Apply Node Template + CST`**.

---

## 3. Reference Color Match, 244 LUTs & Batch Sync

- **Match Reference Color (`Setup` Tab):** Click **`Select Image...`**, pick any reference JPG/PNG, and click **`Match Reference Color`**. Toggle **`Before/After`** in the top bar to compare against the clean CST-normalized camera image, or click **`Restore`** to revert in 1 click.
- **Fine-Tune Sliders (`Primary` & `Color & FX` Tabs):** Every slider and numeric box updates live; check **`Lock`** on any node you prefer to tweak manually with DaVinci Resolve's Color Wheels.
- **244 Built-in LUTs & Custom LUT Baker (`LUT` Tab):** Browse **36 categories / 244 `.cube` LUTs**, step through looks with **`< Previous` / `Next >`**, or type a name and click **`Save LUT`** to bake your active grade into `CutFlow_YourName.cube` inside **`My Custom LUTs`**.
- **Batch Copy Grade (`Batch` Tab):** Click **`Apply to All`** to copy your grade across all photos in the active Photo Album or matching clips in the active Timeline.
