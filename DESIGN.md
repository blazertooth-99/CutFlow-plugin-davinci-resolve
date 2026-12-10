# CutFlow Studio v1.3.1 - Design Direction (`DESIGN.md`)

## Identity & Design Read
Reading this as: compact floating color-grading utility console for DaVinci Resolve 21 Studio colorists and photographers, in a neutral darkroom instrument style, dial `ENERGY 1 / RHYTHM 2 / MOTION 1`.

- **Audience:** Colorists, video editors, and hybrid photographers grading inside DaVinci Resolve 21 Studio (`Photo Page` and `Color Page`).
- **Environment:** Calibrated darkroom workspace alongside Resolve's viewer, scopes, and node graph.
- **Footprint Constraint:** Default `405 x 455 px` (minimum `368 x 420 px`) so every control is visible without scrolling or clipping in a compact floating plugin window.

## Dials
- `ENERGY 1` (Calm): Instrument-grade clarity that stays out of the viewer's peripheral color judgment.
- `RHYTHM 2` (Balanced): Compact 2-row header (`Before/After` compare + selection-first Photo Album creator), 5 beginner-friendly tabs (`Setup`, `Dasar`, `Warna`, `LUT`, `Batch`), and 1 status footer.
- `MOTION 1` (Static / Hover states only): Immediate state feedback on hover, press, and focus without distracting loops.

## Palette & Measured Contrast (WCAG 2.2 AA / AAA)
Strictly neutral darkroom charcoal surfaces (zero blue/purple cast to avoid chromatic adaptation bias) plus **1 deliberate accent** (Warm Tungsten Amber `#F5A524`).

| Token | Hex | Paired Against | Measured Ratio | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| `bg-base` | `#16171A` | `#F3F4F6` (`text-primary`) | `16.29:1` | AAA Pass |
| `bg-surface` | `#202227` | `#F3F4F6` (`text-primary`) | `14.46:1` | AAA Pass |
| `bg-control` | `#262930` | `#F3F4F6` (`text-primary`) | `13.23:1` | AAA Pass |
| `text-secondary` | `#B8BEC9` | `#202227` (`bg-surface`) | `8.52:1` | AAA Pass |
| `text-muted` | `#9AA3B2` | `#1A1C20` (`bg-disabled`) | `6.71:1` | AA Pass |
| `accent-amber` | `#F5A524` | `#141517` (`ink-on-accent`) | `8.95:1` | AAA Pass |
| `accent-hover` | `#FBBF24` | `#141517` (`ink-on-accent`) | `10.94:1` | AAA Pass |
| `border-control` | `#656D7C` | `#16171A` (`bg-base`) | `3.44:1` | Non-Text Pass (>=3:1) |
| `status-info` | `#D1D5DB` on `#1E2025` | - | `11.06:1` | AAA Pass |
| `status-ok` | `#6EE7B7` on `#11261E` | - | `10.44:1` | AAA Pass |
| `status-warn` | `#FDE68A` on `#29200E` | - | `12.90:1` | AAA Pass |
| `status-err` | `#FECACA` on `#2D1316` | - | `11.93:1` | AAA Pass |

## Typography & Spacing
- **UI Font:** `Segoe UI` (Windows) / `SF Pro Text` (macOS) at `11px-12px` for native OS legibility inside Qt/Fusion `UIManager`.
- **Numeric Readouts:** Right-aligned numeric `LineEdit` (`56px` wide) and `Consolas` in the diagnostic inspector so decimals (`0.336`, `+0.00`, `50.00`) align vertically.
- **Radius Scale:** `3px` for dense inputs/sliders, `4px` for buttons and group bars (no pill-shaped controls).

## One-Line Decision Reasons (`R-31`)
- **Neutral Charcoal Theme (`#16171A`):** Colorists judge white balance and skin tone by eye, so neutral achromatic gray prevents chromatic surround bias (`R-21`).
- **Single Tungsten Amber Accent (`#F5A524`):** Marks the single primary action per view and active tab without competing rainbow buttons (`R-29`).
- **5 Beginner-Friendly Tabs (`Setup`, `Dasar`, `Warna`, `LUT`, `Batch`):** Splits grading controls into <= 8 calm rows per view so beginners can learn each stage step-by-step with zero clipping (`R-03`, `C-3`).
- **No Explanatory Banner Paragraphs:** Plain-Indonesian labels, visible Node Graph labels (`CST IN` .. `CREATIVE LUT`), and concise tooltips replace multi-line tutorial boxes (`C-1`, `C-3`).
- **Selection-First Photo Album Creator (`Photo Album` / `Video Timeline` + Name Input + `+ Buat Album`):** Mirrors Resolve's manual *select imported photos -> name album -> create/add* workflow without generating unwanted Media Pool folders (`C-2`).
