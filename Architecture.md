# CutFlow Studio v1.3.2 - Technical Architecture

> **Target Platform:** DaVinci Resolve 21 Studio (Windows & macOS, Official Blackmagic Design Installer - Non-App Store)  
> **Supported Surfaces:** Photo Page (*Photo Album*) & Color Page (*Video Timeline*), PowerGrade Builder, & Post-Production  
> **Design System:** [DESIGN.md](./DESIGN.md) | **Blueprint:** [CutFlow Studio Master Blueprint (FigJam)](https://www.figma.com/board/cmYJB7Hlp9XL7KtvS1DKwb)

---

## 1. Architectural Overview

**CutFlow Studio v1.3.2** dirancang dengan arsitektur **Modular Hybrid** untuk DaVinci Resolve 21 Studio:
1. **Beginner-Friendly Darkroom Console UI (`Python 3 + Native Fusion UIManager`):** Berjalan langsung di dalam proses DaVinci Resolve 21 Studio (`405 x 455 px`, minimum `368 x 420 px`) dalam 5 tab sederhana (`Setup`, `Dasar`, `Warna`, `LUT`, `Batch`) lengkap dengan sakelar `Before/After` dan `Restore` ala *Pocket Grade / CopyCat*.
2. **True Native `Photo Album` (`Sm2MpPhotoAlbumClip`) vs `Timeline` (`Sm2Timeline`) Engine (`src/core/photo_album_driver.py`):** Memisahkan secara murni pembuatan **Photo Album asli** (melalui API `PhotoAlbum` Resolve 21.1+ atau driver Qt5 Windows UI Automation `Create New Photo Album Using Selected Clips...` -> `UiPhotoNewPhotoAlbumDlg` / `Add Photo(s) to Album` tanpa pernah memanggil `CreateEmptyTimeline` atau `AddSubFolder`) dari pembuatan **Timeline**.
3. **Native Pure-Python 12-Node `.drx` Generator (`src/color_engine/drx_builder.py`):** Menghasilkan struktur XML + Zstd Protobuf `.drx` asli Resolve 21 yang menanamkan **Node Label (`F6`)** di seluruh 12 node serta efek native **ResolveFX `Color Space Transform` (`com.blackmagicdesign.resolvefx.colorspacetransformv2`)** dengan *keyed instance string* `OfxImageEffectContextFilter_<clipVersionDbId>_<nodeId>` pada **Node 01 (`CST IN`)** dan **Node 11 (`CST OUT`)**.
4. **DWG Pipeline-Aware CopyCat Preset Decomposer (`Oklab + Exact DWG/sRGB Simulator + PCHIP Residual`):** Memotret frame dasar bersih (`N02..N10` & `N12` bypass, `N01/N11 CST` tetap aktif), mengekstrak parameter ke slider yang bisa langsung di-tweak, dan menamai seluruh LUT dengan template baku **`CutFlow_xxxxxx.cube`**.
5. **Dual-Editing Synchronization (`Plugin UI <-> Resolve Node Grade`):** Memungkinkan user mengedit parameter melalui **Panel Plugin** maupun langsung melalui **Node Grade** berlabel di DaVinci Resolve tanpa saling menimpa.

---

## 2. Fixed 12-Node Atomic Signal Pipeline

Seluruh Master Template CutFlow mempertahankan urutan indeks **12 Serial Nodes** yang konsisten agar engine Python, Copy Preset Solver, Selective Sync, dan Global Performance Mode bekerja deterministik:

```text
[INPUT: Camera LOG / RAW]
   │
   ▼
(N01) CST_IN         ── Camera LOG / RAW -> DaVinci Wide Gamut / DaVinci Intermediate
   │
   ▼  ================ WORKING SPACE: DaVinci Wide Gamut / Intermediate (Pivot = 0.336) ================
(N02) NR             ── Spatial & Temporal Noise Reduction [Default OFF / Global 60fps Bypass]
   │
   ▼
(N03) WB             ── White Balance: Temp (-4000..+4000, def 0) & Tint (-100..+100, def 0.0) [SetCDL]
   │
   ▼
(N04) EXPOSURE       ── Linear Exposure (-4.00..+4.00 EV, def 0.00) & Black Offset [SetCDL]
   │
   ▼
(N05) CONTRAST       ── S-Curve Contrast (0.000..2.000, def 1.000) & Pivot (def 0.336 DWG) [SetCDL]
   │
   ▼
(N06) SATURATION     ── Global Saturation (0.00..100.00, DaVinci Standard def 50.00 = 1.0x) [SetCDL]
   │
   ▼
(N07) HALATION       ── Red/Amber Highlight Edge Bleed (OFX Halation / CutFlow_07_Halation_DWG.dctl)
   │
   ▼
(N08) GLOW           ── Soft Highlight Bloom (Studio OFX Glow) [Global 60fps Bypass]
   │
   ▼
(N09) HSL            ── 8-Vector Hue/Sat/Lum + Skin Tone Protector (CutFlow_09_HSL_8Ch_DWG.dctl)
   │
   ▼
(N10) TONE           ── Highlights, Shadows, Whites, Blacks, Vibrance (CutFlow_10_Tone_DWG.dctl)
   │
   ▼  ======================== DISPLAY SPACE: Rec.709 Gamma 2.4 / sRGB ========================
(N11) CST_OUT        ── DWG / DaVinci Intermediate -> Rec.709 Gamma 2.4 (Video) / sRGB (Photo Page)
   │
   ▼
(N12) CREATIVE_LUT   ── 101 Built-in LUT CutFlow (13 Kategori) / Copy Preset Residual .cube [Get/SetLUT]
```

### Mengapa `CREATIVE_LUT` Berada di Node 12 (Post-`CST_OUT`)?
- Seluruh **101 file `.cube`** di folder `LUT CutFlow/` (13 kategori) dirancang untuk domain **Rec.709 / sRGB gamma-encoded** (sesuai header `# Pasang SESUDAH CST Out`).
- Menempatkan `CREATIVE_LUT` di **Node 12 (sesudah Node 11 `CST_OUT`)** mencegah distorsi *double-gamma* dan pergeseran gamut, sekaligus memastikan penyesuaian Exposure/WB/Contrast/Tone di Node 03–10 tetap beroperasi dengan *headroom* penuh di ruang warna **DaVinci Wide Gamut (DWG)**.

### Mengapa `WB`, `Exposure`, `Contrast`, dan `Saturation` Dipisah ke 4 Node Mandiri (`N03`–`N06`)?
- API Resolve `clip.SetCDL({"NodeIndex": str(idx), ...})` menulis `Slope`, `Offset`, `Power`, dan `Saturation` sekaligus pada satu node.
- Dengan mengisolasi tiap parameter di nodenya sendiri (`N03=WB`, `N04=Exposure`, `N05=Contrast`, `N06=Saturation`), perubahan satu parameter dari Plugin **tidak pernah menimpa** parameter lain, dan user bebas melakukan *bypass* (`Ctrl+D`) atau koreksi manual per node di *Node Graph* Resolve.

---

## 3. Standard DaVinci Parameter Mapping (Slider + Manual Numeric Input)

Setiap kontrol utama di panel CutFlow menggunakan kombinasi **`ui.Slider` + `ui.LineEdit` (input angka manual)** dengan skala standar DaVinci Resolve:

| Node | Parameter | Rentang UI | Default Netral | Mapping Matematika ke Engine Resolve |
| :--- | :--- | :--- | :--- | :--- |
| **N03 `WB`** | `Temp` | `-4000` s/d `+4000` | `0` | Differential R/B CDL Slope (`1 ± norm * 0.45`) dengan kompensasi luma konstan |
| **N03 `WB`** | `Tint` | `-100.0` s/d `+100.0` | `0.0` | Differential G vs R/B CDL Slope (`G: 1 - norm * 0.30`, `R/B: 1 + norm * 0.15`) |
| **N04 `EXPOSURE`** | `Exposure` | `-4.00` s/d `+4.00` EV | `0.00` | Uniform CDL Slope Multiplier (`2.0 ^ (EV * 0.35)` di kurva log DaVinci Intermediate) |
| **N04 `EXPOSURE`** | `Offset` | `-0.100` s/d `+0.100` | `0.000` | Uniform CDL Offset (`R, G, B`) untuk kontrol *black floor / printer lights* |
| **N05 `CONTRAST`** | `Contrast` | `0.000` s/d `2.000` | `1.000` | CDL Power & Slope terkompensasi pada titik Pivot (`p^(1/c)` berpusat di `Pivot`) |
| **N05 `CONTRAST`** | `Pivot` | `0.100` s/d `0.900` | `0.336` | Titik tengah kontras (`0.336` = Middle Gray 18% pada DaVinci Intermediate) |
| **N06 `SATURATION`** | `Saturation` | `0.00` s/d `100.00` | `50.00` | CDL Saturation (`UI / 50.0` -> `0.00x` monochrome s/d `2.00x` boost) |
| **N07–N10** | `Halation / Glow / HSL / Tone` | `-100.0` s/d `+100.0` (`0..100` FX) | `0.0` | Toggle `SetNodeEnabled` + DCTL GPU Shader (`0.336` DI pivot) & Copy Solver |

---

## 4. Parametric Copy Preset Decomposer (`SPEC.md` Engine)

Berbeda dari *LUT generator* konvensional yang membakar seluruh referensi menjadi 1 LUT tertutup (*black-box*), modul `copy_param_solver.py` mengekstrak foto referensi (`JPG / JPEG / PNG`) menjadi parameter eksplisit 12-Node:

1. **Clean Base Still Capture:** Plugin mencatat status aktif Node `N07` (Halation), `N08` (Glow), dan `N12` (LUT), menonaktifkannya sementara, lalu memanggil `project.ExportCurrentFrameAsStill()` agar frame sumber bersih dari efek/LUT sebelumnya.
2. **Perceptual Oklab Analysis (`NumPy` + `Pillow`):** Frame sumber dan foto referensi di-downsample ke `256px`, dikonversi dari sRGB ke Linear RGB lalu ke ruang persepsi **CIE Oklab (`L, a, b`)**.
3. **Multi-Node Parameter Extraction:**
   - **`N03 WB (Temp & Tint)`:** Menghitung pergeseran vektor kromatisitas `(Δa, Δb)` pada piksel *near-neutral midtones* (`0.25 < L < 0.80`), lalu memetakannya ke skala `Temp (-4000..+4000)` dan `Tint (-100..+100)`.
   - **`N04 Exposure (EV)` & `Offset`:** Menghitung rasio median luminans (`P50`) untuk `Exposure EV` dan pergeseran persentil bawah (`P03`) untuk `Black Offset`.
   - **`N05 Contrast`:** Mengukur rasio rentang inter-kuantil `(P85 - P15)` sumber terhadap referensi di sekitar pivot untuk menghasilkan nilai `Contrast (0.500..1.600, base 1.000)`.
   - **`N06 Saturation`:** Menghitung rasio rata-rata kroma `sqrt(a^2 + b^2)` (dengan bobot proteksi area *skin tone* jika opsi *Protect Skin* aktif) ke skala DaVinci `0.00..100.00` (`50.00` netral).
   - **`N02 NR`, `N07 Halation`, & `N08 Glow` Heuristics:**
     - *NR:* Membandingkan varians frekuensi tinggi (Laplacian mikro) di area bayangan gelap.
     - *Halation:* Mendeteksi ekses kanal merah (`R - G`) pada cincin piksel di tepi area *specular highlight* (`L > P95`).
     - *Glow:* Mendeteksi *soft halo falloff* lebar di sekitar sumber cahaya terang.
   - **`N09 8-Channel HSL` & `N10 Tone`:** Menghitung residu pergeseran `Hue / Sat / Lum` pada 8 sektor sudut warna serta residu 4 kuantil tonal (`Shadows, Blacks, Highlights, Whites`).
4. **Node 12 (`CREATIVE_LUT`) Finishing Options:**
   - **Mode A - *Auto-Match Built-in `LUT CutFlow` + Parameter Compensation*:** Membandingkan *fingerprint* Oklab 64-patch dengan 101 LUT bawaan, menerapkan kandidat terbaik ke Node 12, sekaligus mengkompensasi parameter `N03-N10` agar tidak menggandakan kontras/saturasi LUT.
   - **Mode B - *Filmic PCHIP Residual `.cube` Baker*:** Membakar sisa kurva monotonik PCHIP 5-titik, *3-zone split-toning*, dan *8-sector hue warper* yang dihaluskan pada kisi 3D `33x33x33` Rec.709 di Node 12 tanpa matriks kovarians MKL.

---

## 5. Dual-Editing & Per-Clip State Persistence

DaVinci Resolve 21 Scripting API menyediakan `SetCDL()`, `SetNodeEnabled()`, `SetLUT()`, dan `GetLUT()`, tetapi **tidak menyediakan `GetCDL()`** maupun pembacaan parameter internal OFX/DCTL. Untuk memenuhi spesifikasi **2 Pilihan Edit (1. Via Node Grade atau 2. Via Plugin)**:

1. **Per-Node Selective Write:** Mengubah slider `Exposure` hanya memanggil `SetCDL` pada `NodeIndex = 4` (`N04`). Node `N03`, `N05`, `N06`, dst. sama sekali tidak disentuh.
2. **Per-Node Manual Lock (`[Lock]` Toggle):** Jika user memutar *Color Wheels* secara manual pada sebuah node di Resolve, user dapat mencentang `[Lock]` pada baris node tersebut di panel CutFlow agar slider maupun *Selective Sync* tidak menimpa koreksi manualnya.
3. **2-Way Node 12 LUT Read-Back:** Menggunakan `clip.GetLUT(12)` untuk mendeteksi secara langsung apabila user mengganti `.cube` LUT lewat klik kanan di *Node Graph* Resolve.
4. **Per-Clip Metadata Memory (`CutFlow_State`):** Seluruh nilai slider, angka manual, dan status *Lock* disimpan sebagai JSON ke `clip.SetMetadata("CutFlow_State", ...)` ditambah *fallback cache* lokal berdasarkan `clip.GetUniqueId()`. Berpindah klip dan menekan `Sync Active Clip` langsung memulihkan seluruh nilai parameter klip tersebut.

---

## 6. Struktur Direktori Workspace & Deployment

```text
CutFlow/
├── SPEC.md                              # Dokumen spesifikasi kebutuhan awal
├── GOALS.md                             # Visi produk, KPI, & batasan v1.0.0
├── Architecture.md                      # Dokumen arsitektur teknis ini
├── INSTALLATION_GUIDE.md                # Panduan instalasi & perakitan Master .drx
├── CHANGELOG.md                         # Release notes & riwayat versi
├── FEATURE_TRACKER.md                   # Matriks status implementasi fitur
├── BUILD_LOG.md                         # Catatan build, audit LUT, & log installer
├── README.md                            # Ringkasan repositori CutFlow
├── LUT CutFlow/                         # 13 Kategori / 101 Built-in Rec.709 .cube LUTs
├── assets/
│   ├── dctl/
│   │   ├── CutFlow_07_Halation_DWG.dctl # Shader Halation DWG (Node 07)
│   │   ├── CutFlow_09_HSL_8Ch_DWG.dctl  # Shader 8-Ch HSL + Skin Lock (Node 09)
│   │   └── CutFlow_10_Tone_DWG.dctl     # Shader Photographic Tone Pivot 0.336 (Node 10)
│   └── master_templates/
│       └── TEMPLATE_SPECS.json          # Definisi 5 Master Node Template (.drx)
├── src/
│   ├── core/
│   │   ├── constants.py                 # Indeks 12-Node, standar skala DaVinci, path
│   │   ├── lut_catalog.py               # Multi-grid .cube parser (16^3-64^3) & indexer
│   │   └── resolve_bridge.py            # API wrapper, SetCDL N03-06, Metadata, Sync
│   ├── color_engine/
│   │   └── copy_param_solver.py         # Oklab Parametric Decomposer + Residual Baker
│   └── ui/
│       └── panel_app.py                 # Fusion UIManager 4-Tab Panel (Slider + Input)
├── dist/
│   └── CutFlow_Panel.py                 # Hasil bundle 1-file siap jalan di Resolve 21
└── tools/
    ├── build_single_file.py             # Bundler src/* -> dist/CutFlow_Panel.py
    ├── install_resolve21.py             # Cross-platform installer (Win/macOS)
    └── install_resolve21.ps1            # One-click PowerShell launcher (Windows)
```
