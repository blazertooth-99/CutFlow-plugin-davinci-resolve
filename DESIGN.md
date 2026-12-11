# CutFlow Studio v1.4.0 - Design Direction (`DESIGN.md`)

## Identity & Design Read
Compact floating color-grading console for DaVinci Resolve 21 Studio colorists and photographers, styled as a calibrated neutral darkroom instrument with a single signature **CutFlow Teal (`#00dbc2`)** accent (`ENERGY 1 / RHYTHM 2 / MOTION 1`).

- **Audience:** Colorists, video editors, and hybrid photographers grading inside DaVinci Resolve 21 Studio (`Color Page` & `Photo Page`).
- **Environment:** Calibrated darkroom workspace alongside Resolve's viewer, scopes, gallery, and node graph.
- **Footprint Constraint:** Default `424 x 480 px` (minimum `384 x 448 px`) with a dedicated `44-52 px` 2-line status footer so no control or alert text ever clips.

## Dials
- `ENERGY 1` (Calm): Achromatic darkroom surfaces prevent chromatic surround bias while grading skin tones and white balance.
- `RHYTHM 2` (Balanced): Clean 1-row Plan B target header (`Before/After` + `Refresh` + `Auto`), 5 English tabs (`Setup`, `Primary`, `Color & FX`, `LUT`, `Batch`), and 1 unclipped 2-line status footer.
- `MOTION 1` (Immediate state feedback): Crisp hover, focus, and active toggle states with zero distracting animation loops.

## Palette & Measured Contrast (WCAG 2.2 AA / AAA)
Strictly neutral darkroom charcoal surfaces plus **1 deliberate primary accent** (**CutFlow Teal `#00dbc2`** paired with dark ink `#0B1413`).

| Token | Hex | Paired Against | Measured Ratio | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| `bg-base` | `#16171A` | `#F3F4F6` (`text-primary`) | `16.29:1` | AAA Pass |
| `bg-surface` | `#202227` | `#F3F4F6` (`text-primary`) | `14.46:1` | AAA Pass |
| `bg-control` | `#262930` | `#F3F4F6` (`text-primary`) | `13.23:1` | AAA Pass |
| `text-secondary` | `#B8BEC9` | `#202227` (`bg-surface`) | `8.52:1` | AAA Pass |
| `text-muted` | `#9AA3B2` | `#1A1C20` (`bg-disabled`) | `6.71:1` | AA Pass |
| `accent-teal` | `#00dbc2` | `#0B1413` (`ink-on-accent`) | `10.52:1` | AAA Pass |
| `accent-hover` | `#26EBD4` | `#0B1413` (`ink-on-accent`) | `12.41:1` | AAA Pass |
| `border-control` | `#656D7C` | `#16171A` (`bg-base`) | `3.44:1` | Non-Text Pass (>=3:1) |
| `status-info` | `#E5E7EB` on `#1E2025` | - | `12.63:1` | AAA Pass |
| `status-ready` | `#5EEAD4` on `#0D2A27` | - | `10.18:1` | AAA Pass |
| `status-warn` | `#FDE68A` on `#29200E` | - | `12.90:1` | AAA Pass |
| `status-err` | `#FECACA` on `#2D1316` | - | `11.93:1` | AAA Pass |

## Typography & Layout Decisions
- **UI Language:** 100% clear, beginner-friendly English (`Setup`, `Primary`, `Color & FX`, `LUT`, `Batch`), free of third-party `"CopyCat"` branding.
- **Plan B Single-Row Header:** Dropping the in-plugin Add Photo Album / Add Timeline row gives vertical breathing room for the new **`Template`** selector (8/12/14/20-Node PowerGrades) and the **44px unclipped status footer**.
- **Numeric Precision:** Right-aligned `52px` numeric `LineEdit` boxes paired with every slider (`0.336`, `+0.00`, `50.00`) plus `R` mini-reset buttons.
