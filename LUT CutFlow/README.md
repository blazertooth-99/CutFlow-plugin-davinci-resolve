# Rec.709 Creative Look LUT Pack (143 LUTs, 23 looks)

Creative "end look" LUTs for DaVinci Resolve. `.cube`, 33-point, display-referred.

## Where to put them in Resolve

```
Node 1: CST  (Input = your camera log  ->  Output = Rec.709 / Gamma 2.4, or sRGB)
Node 2: Balance / exposure / white balance
Node 3: LUT from this pack      <- here
```

1. Copy the folders into Resolve's LUT folder
   (Project Settings > Color Management > Lookup Tables > Open LUT Folder), then click
   Update Lists. Or right-click a node > LUTs > browse to a file.
2. Set 3D LUT interpolation to **Tetrahedral** in Project Settings > Color Management.
3. Balance the shot first (Node 2). Every LUT assumes a correctly exposed Rec.709 image.
4. To reduce the look, use the node's **Key > Key Output Gain** (e.g. 0.6), or pick the
   `Soft` variant.

Do **not** put these on log footage directly. They expect the output of a CST to Rec.709/sRGB.

## Variants

Each look folder has: `01 Standard`, `02 Soft` (60%), `03 Strong` (130%), plus 3 flavours
(warmer, cooler, faded, brighter, darker, depending on the look). The Fujifilm folder has
11 separate film simulations.

## Looks

| # | Folder | Character |
|---|---|---|
| 1 | 01_Kodachrome_64 | Slide film, deep blacks, punchy reds/yellows, deep blue sky |
| 2 | 02_Palm_Springs | Bright sun, cyan skies, warm earth tones |
| 3 | 03_Portra_400 | Soft contrast, peach skin, pastel highlights |
| 4 | 04_Portra_800 | Warmer, richer Portra, teal shadows |
| 5 | 05_Fashion_Film | Glossy editorial contrast, glowing skin |
| 6 | 06_Nomad | Earthy travel tones, olive greens, dusty blues |
| 7 | 07_Filmmaker | Balanced narrative film look |
| 8 | 08_Portrait_160 | Low contrast, natural skin, quiet colour |
| 9 | 09_Road_Runner | Punchy action contrast, vivid colour |
| 10 | 10_Moody_Aqua | Cool teal mood, muted greens |
| 11 | 11_Lomography | Cross-processed toy camera colour |
| 12 | 12_Kodak_Portra_Standard | Warm gold highlights, faded blacks |
| 13 | 13_Elite_Chrome | Vivid E-6 slide, strong blues/greens |
| 14 | 14_Brooklyn | Urban cool steel, muted warms |
| 15 | 15_Hollywood | Blockbuster teal and orange |
| 16 | 16_Creatives | Faded art-house, indigo shadows, peach highlights |
| 17 | 17_Vintage_Fox | Retro warm, milky shadows |
| 18 | 18_Fast_Film | High-ISO grit, greenish lifted blacks |
| 19 | 19_Dusk | Twilight blues and violets |
| 20 | 20_Portrait | Skin-first soft look |
| 21 | 21_Lightroom_Aesthetic | Bright matte pastel, Instagram style |
| 22 | 22_Dark_Aesthetic | Dark, faded, desaturated, warm skin |
| 23 | 23_Fujifilm_Simulations | Provia, Velvia, Astia, Classic Chrome, Classic Neg, Eterna, Eterna Bleach Bypass, Pro Neg Hi, Nostalgic Neg, Reala Ace, Acros |

`_Previews/` shows every variant on a test chart (ColorChecker, skin swatches, grey ramp,
hue sweep). `_Skill/` holds the generator so you can tweak recipes and rebuild.

## Notes

- These are original recipes inspired by each look's description, not copies of the
  freepresets.com files.
- LUTs cannot add grain, halation or vignette. Add those in Resolve (Film Grain, Halation,
  Vignette) after the LUT node for a fuller film feel.
- Rebuild: `node _Skill/creative-lut-rec709/scripts/build-pack.mjs --out MyPack`
  (Node 18+, `sharp` optional for previews).
