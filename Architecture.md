# CutFlow Studio v1.4.0 - Technical Architecture

> **Target Platform:** DaVinci Resolve 21 Studio (Windows & macOS, Official Blackmagic Design Installer — Non-App Store)  
> **Supported Sequences:** Manually created **Photo Albums** (`Sm2MpPhotoAlbumClip`) & **Video Timelines** (`Sm2Timeline`)  
> **Design System:** [DESIGN.md](./DESIGN.md) | **Engineering Skill:** [SKILL.md](./SKILL.md)

---

## 1. Architectural Overview (`v1.4.0` — Plan B + Multi-Template PowerGrades)

1. **English Teal (`#00dbc2`) Darkroom Console (`src/ui/panel_app.py`):** Runs inside DaVinci Resolve's native Fusion `UIManager` (`424 x 480 px`, minimum `384 x 448 px`) with 5 focused tabs (`Setup`, `Primary`, `Color & FX`, `LUT`, `Batch`), live `Before/After` compare, 1-click `Restore`, and a `44 px` 2-line unclipped alert footer.
2. **Plan B Sequence Detector & Color Page Gallery Driver (`src/core/photo_album_driver.py`, `src/core/resolve_bridge.py`):**
   - Cross-references `detect_active_sequence_from_resolve_log()` (`Current sequence (<Name>) is changed`) against `list_existing_photo_album_names()` (`Sm2MpPhotoAlbumClip`) and `_get_all_sm2timeline_names()` (`Sm2Timeline`).
   - Routes **Video Timelines** directly through Resolve's `NodeGraph` / `SetCDL` / `SetLUT` Python API, and routes **Photo Albums** (`PhotoAlbumVirtualClipProxy`) through full-state `.drx` compilation + `Project.GetGallery()` (`CutFlow Live`) + Color Page Gallery `Apply Grade`.
3. **Multi-Template Native `.drx` PowerGrade Builder (`src/color_engine/drx_builder.py`):**
   - Pure-Python Zstandard + Protobuf `.drx` compiler (with companion `96x54` `.png` thumbnail generator) supporting Serial Nodes (`F7.8 = 44`), Parallel Mixers (`F7.8 = 68`), Compound Masking Nodes (`F7.8 = 126`), keyed ResolveFX OpenFX bindings (`OfxImageEffectContextFilter_<clipVerUuid>_<nodeId>`), Primary CDL (`corrector_type = 1`), and 3D `.cube` LUT bindings (`0x860000A0/A1`).
4. **DWG Pipeline-Aware Reference Color Solver (`src/color_engine/copy_param_solver.py`):**
   - Captures a clean CST-normalized base frame, simulates the DaVinci Wide Gamut / Intermediate pipeline in vectorized NumPy, decomposes reference colors into editable Primary, 8-Color HSL, and 4-Zone Shadow/Tone sliders, and either bakes a monotonic PCHIP `CutFlow_Copy_*.cube` residual LUT or matches the closest LUT from **244 built-in `.cube` LUTs across 36 categories** (`src/core/lut_catalog.py`).

---

## 2. Four Multi-Level Node Grade / PowerGrade Topologies

### Template 1: `Simple Grade (8 Nodes - Beginner)`
```text
(01) CST IN -> (02) WHITE BALANCE -> (03) EXPOSURE -> (04) CONTRAST
   -> (05) SATURATION -> (06) SHADOW -> (07) CST OUT -> (08) LUT
```

### Template 2: `Standard Grade (12 Nodes - Balanced)`
```text
(01) CST IN -> (02) DENOISE -> (03) WHITE BALANCE -> (04) EXPOSURE -> (05) CONTRAST -> (06) SATURATION
   -> (07) HALATION -> (08) GLOW -> (09) HSL -> (10) SHADOW / TONE -> (11) CST OUT -> (12) LUT
```

### Template 3: `Masking Grade (14 Nodes - Intermediate)`
```text
(01) DENOISE -> (02) CST IN -> (03) WHITE BALANCE -> (04) EXPOSURE -> (05) CONTRAST
   -> (06) SATURATION -> (07) SHADOW -> (08) HSL -> (09) COLOR CORR -> (10) VIGNETTE
   -> (11) MASKING [Compound: SUBJECT MASK -> BG MASK] -> (12) BLUR -> (13) CST OUT -> (14) LUT
```

### Template 4: `Effect PowerGrade (20 Nodes - Pro Parallel)`
```text
(01) DENOISE -> (02) CST IN -> (03) WHITE BALANCE -> (04) EXPOSURE -> (05) CONTRAST
   -> (06) SATURATION -> (07) SHADOW -> (08) HSL -> (09) COLOR CORR -> (10) MASKING [Compound]
   ├──> (11) HALATION   ──┐
   ├──> (12) GLOW       ──┼──> (14) Parallel FX Mixer 1
   └──> (13) ANY EFFECT ──┘       ├──> (15) VIGNETTE    ──┐
                                  ├──> (16) RADIAL BLUR ──┼──> (18) Parallel Optics Mixer 2
                                  └──> (17) LENS BLUR   ──┘       └──> (19) CST OUT -> (20) LUT
```

---

## 3. Workspace Layout

```text
CutFlow/
├── .agents/skills/cutflow-davinci-resolve/SKILL.md  # Auto-discovered AI engineering skill
├── SKILL.md                             # Root engineering & Resolve 21 knowledge base
├── README.md                            # English overview & Plan B quick-start
├── DESIGN.md                            # Teal #00dbc2 UI tokens & WCAG contrast table
├── Architecture.md                      # Multi-template DWG & Photo Album architecture
├── INSTALLATION_GUIDE.md                # Installation & template usage guide
├── CHANGELOG.md                         # Release notes (v1.0.0 -> v1.4.0)
├── FEATURE_TRACKER.md                   # Feature completion matrix
├── BUILD_LOG.md                         # Engineering & verification build log
├── LUT CutFlow/                         # 36 Categories / 244 Built-in Lancea_*.cube LUTs
├── assets/
│   ├── dctl/                            # 3 Custom DaVinci Wide Gamut DCTL shaders
│   └── master_templates/TEMPLATE_SPECS.json
├── src/
│   ├── core/
│   │   ├── constants.py                 # 4 PowerGrade templates, CST profiles, 36 LUT categories
│   │   ├── lut_catalog.py               # 244-LUT indexer & 64-patch Oklab matcher
│   │   ├── photo_album_driver.py        # Resolve log sequence detector & Color Page Gallery driver
│   │   └── resolve_bridge.py            # Plan B sequence router, dynamic role drivers & Batch Sync
│   ├── color_engine/
│   │   ├── system_luts.py               # System CST, 8-Ch HSL & 4-Zone Tone .cube bakers
│   │   ├── drx_builder.py               # Pure-Python 8/12/14/20-Node Zstd/Protobuf .drx compiler
│   │   └── copy_param_solver.py         # DWG Reference Color Solver & PCHIP Residual Baker
│   └── ui/
│       └── panel_app.py                 # English Teal #00dbc2 Fusion UIManager Console
├── dist/
│   └── CutFlow_Panel.py                 # Single-file bundle deployed to Resolve 21 Scripts
└── tools/
    ├── build_single_file.py             # Modular bundler + AST validator
    ├── install_resolve21.py             # Cross-platform Resolve 21 Studio installer
    └── install_resolve21.ps1            # 1-click Windows PowerShell installer
```
