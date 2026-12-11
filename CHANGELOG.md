# Changelog & Release Notes - CutFlow Studio

Seluruh perubahan penting, perbaikan bug, pembaruan mesin warna, dan perombakan antarmuka pada proyek **CutFlow Studio** didokumentasikan pada file ini.

---

## [1.4.0] - 2026-12-11

### Release Summary (`CutFlow Studio v1.4.0` - Plan B Sequence Detection, 4 Multi-Level PowerGrades, English Teal `#00dbc2` UI, 244 LUTs & `SKILL.md`)
Release `v1.4.0` implements the complete **Plan B + PowerGrade CutFlow** specification: removing the in-plugin Add Photo Album / Add Timeline bar in favor of 100% reliable manual Photo Album & Timeline detection (`davinci_resolve.log` + Media Pool + Color Page Gallery driver), introducing **4 selectable Node Grade / PowerGrade Templates** (8-Node Beginner up to 20-Node Pro Parallel with Compound Masking & Dual Parallel Mixers), refreshing the UI in **100% English** with signature **Teal (`#00dbc2`)**, indexing **244 built-in `.cube` LUTs across 36 categories**, and adding **`SKILL.md`**.

### Added, Changed & Fixed (`v1.4.0`)
- **Plan B Workflow & Ground-Truth `Photo Album` vs `Timeline` Detection (`src/core/photo_album_driver.py`, `src/core/resolve_bridge.py`):**
  - Removed ONLY the Header Row 2 Add Photo Album / Add Timeline creation bar (`CmbSyncTarget`, `EdtAlbumName`, `BtnSyncMedia`); users create Photo Albums or Timelines natively in DaVinci Resolve's Media Pool.
  - Added `detect_active_sequence_from_resolve_log()` (`Current sequence (<Name>) is changed`) cross-referenced against `list_existing_photo_album_names()` (`Sm2MpPhotoAlbumClip`) and `_get_all_sm2timeline_names()` (`Sm2Timeline`) so active Photo Albums are never confused with background Timelines in Resolve `21.0.4`.
  - Added `PhotoAlbumVirtualClipProxy` + `apply_drx_via_gallery_to_photo_album()` (`Project.GetGallery()` -> `"CutFlow Live"` Still Album + Color Page Gallery `Apply Grade` using strictly Qt5-supported `UIA_Name = 30005` & `ControlType = 30003` + calibrated `< 45ms` middle-click and `Ctrl+A` Batch Apply) plus full-state Primary CDL + 3D `.cube` LUT baking inside `.drx` files and companion `96x54` `.png` thumbnails.
- **4 Multi-Level Node Grade / PowerGrade Templates (`src/core/constants.py`, `src/color_engine/drx_builder.py`):**
  - `Simple Grade (8 Nodes - Beginner)`: 2x4 clean essential DWG layout.
  - `Standard Grade (12 Nodes - Balanced)`: 2x6 balanced DWG layout with Denoise, Halation, Glow, 8-Ch HSL & Shadow/Tone.
  - `Masking Grade (14 Nodes - Intermediate)`: 3-row layout with Vignette, native **Compound `MASKING` Node (`F7.8 = 126`)**, and Blur.
  - `Effect PowerGrade (20 Nodes - Pro Parallel)`: Full studio layout matching the FigJam `Power Grade CutFlow` diagram with Compound `MASKING` + **Parallel FX Mixer 1 (`F7.8 = 68`: Halation / Glow / Any Effect)** + **Parallel Optics Mixer 2 (`F7.8 = 68`: Vignette / Radial Blur / Lens Blur)** + `CST OUT -> LUT`.
  - Automatically syncs all 4 templates into Resolve's **`CutFlow PowerGrades`** Gallery album.
- **Signature Teal (`#00dbc2`) English Darkroom UI & Unclipped Footer (`src/ui/panel_app.py`, `DESIGN.md`):**
  - Switched the entire CutFlow plugin UI, tooltips, and diagnostics to clear **English**.
  - Updated primary buttons, active tabs, focus borders, and slider fill to **Teal `#00dbc2`** (`10.5:1` WCAG AAA dark ink `#0B1413`).
  - Removed `"CopyCat"` branding text from Section 2 (`"2. Match Reference Color (Copy Preset)"`) and diagnostics.
  - Fixed bottom status/alert text clipping by expanding `LblAlertBanner` to `MinimumSize: [0, 44]` (`MaximumSize: [16777215, 52]`, `WordWrap: True`) inside a `424 x 480 px` console window.
- **36-Category / 244-LUT Collection (`LUT CutFlow/`, `src/core/lut_catalog.py`, `tools/install_resolve21.py`):**
  - Indexed and synced all **244 `Lancea_*.cube` LUTs across 36 categories** into `Support/LUT/CutFlow/` while cleaning obsolete legacy category folders and updating the Oklab 64-patch matcher (`lut_fingerprints_v4.json`).
- **Engineering Knowledge Base (`SKILL.md` & `.agents/skills/cutflow-davinci-resolve/SKILL.md`):**
  - Documented Resolve 21 `Sm2MpPhotoAlbumClip` internals, `.drx` Zstd/Protobuf node types (`44`, `68`, `126`), verified `Project.db` CDL/LUT tags, and Qt 5.15 `qwindows.dll` UIA rules.

---

## [1.3.2] - 2026-12-10

### Ringkasan Rilis (`CutFlow Studio v1.3.2` - Crash-Free Native Photo Album Automation for Thumbnail & List View)
Rilis perbaikan kritis `v1.3.2` mengatasi bug *force close* / menghilangnya jendela plugin ketika menekan **`+ Photo Album`**, menambahkan dukungan penuh mode **Thumbnail View** (`mediaPoolClipThumbViewWidget`) maupun **List View** (`mediaPoolClipView`), serta mengotomasi penuh alur manual pembuatan & pembukaan **Photo Album** asli DaVinci Resolve 21 hingga langsung siap di-grading.

### Fixed & Improved (Perbaikan Kritis `v1.3.2`)
- **Perbaikan Force Close / Jendela Plugin Menghilang saat `+ Photo Album` (`src/core/photo_album_driver.py`, `src/ui/panel_app.py`):**
  - Menghapus total penggeseran jendela ke koordinat luar layar (`x = -3200`) yang sebelumnya membuat panel CutFlow tampak menghilang / *force close* saat mencari Media Pool.
  - Menghapus seluruh pengiriman tombol `VK_ESCAPE` agar tidak pernah memicu `QDialog::reject()` yang menutup paksa jendela `UIManager` CutFlow di dalam DaVinci Resolve.
  - Menambahkan deklarasi eksplisit `argtypes` / `restype` 64-bit pada seluruh pemanggilan Win32 & COM `ctypes` serta pembungkus *crash-safe* pada `on_sync_media` dan `ResolveBridge`.
- **Dukungan Penuh Media Pool Thumbnail View & List View + Seleksi Foto Otomatis (`src/core/photo_album_driver.py`):**
  - Mendeteksi seluruh mode tampilan Media Pool DaVinci Resolve 21: **Thumbnail / Filmstrip View** (`mediaPoolClipThumbViewWidget`), **List / Metadata View** (`mediaPoolClipView`), serta `frameClipViewContainer` (`UiQMediaPoolClipViewContainer`).
  - Mengimplementasikan alur identik dengan flow manual DaVinci Resolve: menyeleksi foto di bin secara otomatis bila pengguna belum menyeleksi foto (`mp.SetSelectedClip` + `Ctrl+A` atau `Shift+Arrow` terverifikasi via `mp.GetSelectedClips()`), klik kanan tepat pada thumbnail foto terpilih -> **`Create New Photo Album Using Selected Clips...`** -> mengisi nama pada dialog **`New Photo Album`** (`UiPhotoNewPhotoAlbumDlg`) -> menekan **`Create`**.
- **Pembukaan & Aktivasi Otomatis Photo Album Siap Grading (`src/core/resolve_bridge.py`, `src/ui/panel_app.py`):**
  - Setelah `Photo Album` dibuat (atau saat menekan tombol **`Muat`** setelah membuat Photo Album secara manual di Media Page), CutFlow otomatis membuka/mengaktifkan `Photo Album` (`Open Album`), membaca klip foto pertama (`GetCurrentVideoItem` + fallback `GetItemListInTrack`), dan berpindah ke tampilan grading sehingga foto langsung siap dipasang **12-Node CST Berlabel**, **Copy Warna Referensi**, dan **101 LUT `CutFlow_xxxxxx`**.

---

## [1.3.1] - 2026-12-10

### Ringkasan Rilis (`CutFlow Studio v1.3.1` - True Native DaVinci Resolve `Photo Album` vs `Timeline` Separation)
Rilis perbaikan `v1.3.1` menyempurnakan fitur tambah **Photo Album** agar 100% menghasilkan objek **Photo Album asli DaVinci Resolve 21** (`Sm2MpPhotoAlbumClip` berikon tumpukan foto, bukan objek Timeline), sehingga pengguna dapat memilih secara eksplisit antara menambah **Photo Album** atau **Timeline** persis seperti menu native DaVinci Resolve.

### Fixed & Improved (Perbaikan & Penyempurnaan `v1.3.1`)
- **Pembuatan Objek `Photo Album` Asli DaVinci Resolve (`src/core/photo_album_driver.py`, `src/core/resolve_bridge.py`):**
  - Menghapus fallback `CreateEmptyTimeline` / `CreateTimelineFromClips` dari mode **Photo Album** yang sebelumnya membuat hasil tambah Photo Album tetap berwujud Timeline (`Sm2MpTimelineClip`).
  - Menambahkan driver native **Photo Album** berbasis **Windows UI Automation (`UIAutomationCore.dll` / Qt5 `QWindowsUiaMainProvider`)** + dukungan API `PhotoAlbum` native Resolve 21.1+ yang langsung menjalankan alur resmi DaVinci Resolve pada foto terpilih di Media Pool:
    - **`Create New Photo Album Using Selected Clips...`** -> mengisi dialog native `UiPhotoNewPhotoAlbumDlg` (`lineEditName` + `btnCreate`) untuk membuat objek **`Sm2MpPhotoAlbumClip` (`Photo Album`)** baru dengan ikon tumpukan foto asli DaVinci Resolve.
    - **`Add Photo(s) to Album`** -> menambahkan foto terpilih ke dalam objek **Photo Album** yang sudah ada tanpa membuat Timeline maupun folder baru.
- **Pemisahan Tegas Pilihan `Photo Album` vs `Timeline` (`src/ui/panel_app.py`, `src/core/constants.py`):**
  - Dropdown atas kini menyajikan dua pilihan jelas seperti menu DaVinci Resolve:
    - **`Photo Album`** (`+ Photo Album` / `+ Tambah Foto`) -> membuat atau menambah **Photo Album** asli DaVinci Resolve dengan profil warna otomatis **Foto sRGB**.
    - **`Timeline`** (`+ Timeline`) -> membuat atau menambah **Timeline** standar DaVinci Resolve (`CreateTimelineFromClips` / `AppendToTimeline`).
  - Deteksi `is_photo_album_mp_item` dan `list_existing_photo_album_names` kini membedakan `Sm2MpPhotoAlbumClip` dari `Sm2Timeline` secara akurat sehingga daftar Photo Album tidak pernah tercampur dengan Timeline.

---

## [1.3.0] - 2026-12-09

### Ringkasan Rilis (`CutFlow Studio v1.3.0` - Native ResolveFX CST In/Out + 12 Node Labels, Selection-First Photo Album, `CutFlow_xxxxxx` LUTs & Beginner-Friendly CopyCat UI)
Rilis `v1.3.0` menyelesaikan tujuh pembaruan utama untuk penyempurnaan pengalaman pemula maupun colorist profesional, terinspirasi dari alur praktis **Pocket Grade / CopyCat**:

### Added & Improved (Fitur Baru & Optimalisasi)
- **Native Pure-Python 12-Node `.drx` Generator (`src/color_engine/drx_builder.py`):**
  - Menghasilkan file `.drx` asli DaVinci Resolve 21 lengkap dengan efek **ResolveFX `Color Space Transform` (`com.blackmagicdesign.resolvefx.colorspacetransformv2`)** yang benar-benar terpasang dan terkonfigurasi otomatis pada **Node 01 (`CST IN`: Kamera -> DaVinci Wide Gamut / Intermediate)** dan **Node 11 (`CST OUT`: DWG/DI -> Rec.709 2.4 / Foto sRGB)**.
  - Menyertakan *keyed OFX instance binding* (`OfxImageEffectContextFilter_<clipVersionDbId>_<nodeId>`) sehingga seluruh parameter CST terikat sempurna di DaVinci Resolve 21 tanpa perlu menekan `Alt+S` manual atau menyimpan `.drx` awal.
  - Memasang efek **Studio Motion Effects Spatial NR** di Node 02, **ResolveFX Halation** di Node 07, dan **ResolveFX Glow** di Node 08 dalam tata letak grid 2x6 yang rapi.
- **Node Label Jelas pada Seluruh 12 Node di Node Graph:**
  - Setiap node kini otomatis menampilkan label peruntukan parameternya langsung di *Node Graph* DaVinci Resolve: `#01 CST IN`, `#02 DENOISE (NR)`, `#03 WHITE BALANCE`, `#04 EXPOSURE`, `#05 CONTRAST`, `#06 SATURATION`, `#07 HALATION`, `#08 GLOW`, `#09 HSL COLOR`, `#10 TONE`, `#11 CST OUT`, `#12 CREATIVE LUT`.
- **Alur Pembuatan Photo Album Sesuai Flow Manual Resolve (Tanpa Generate Folder):**
  - Menghapus pembuatan folder/bin otomatis (`AddSubFolder`) di Media Pool.
  - Mengikuti alur natural pengguna: **Import beberapa foto -> Select foto di Media Pool -> Ketik nama Photo Album (`EdtAlbumName`) -> Klik `+ Buat Album` (atau `+ Tambah Foto` untuk menambahkan foto terpilih ke Photo Album yang sudah ada)**.
- **Standarisasi Penamaan Seluruh LUT ke Template `CutFlow_xxxxxx.cube`:**
  - Seluruh **101 LUT bawaan** di 13 kategori serta setiap LUT hasil **Copy Preset** dan **Simpan LUT** kini memakai format baku `CutFlow_<NamaPreset>.cube` (beserta header `TITLE "CutFlow_<NamaPreset>"`) sehingga mudah dikenali di daftar LUT DaVinci Resolve.
- **Penyederhanaan Tab ke-4 (`LUT`) & Seluruh Pilihan Menu Ramah Pemula:**
  - **Tab ke-4 (`LUT`) Lebih Simple:** Menampilkan status LUT aktif, pilihan kategori ramah pemula (*Dark Aesthetic*, *Fuji Film*, *Portrait*, *LUT Saya*, dll.), *live preview* otomatis saat memilih `CutFlow_xxxxxx` dari dropdown atau tombol `< Sebelumnya` / `Berikutnya >`, 3 tombol rekomendasi Copy Preset, serta fitur **Simpan LUT (`CutFlow_xxxxxx.cube`)** yang dapat membakar grade aktif kapan saja.
  - **Menu Lebih Sederhana:** Pilihan kamera dan output disederhanakan menggunakan bahasa sehari-hari, perubahan `8 Warna (HSL)` langsung teraplikasi otomatis tanpa tombol ekstra, serta dilengkapi sakelar **`Before/After`** (membandingkan gambar asli CST vs hasil grade) dan tombol **`Restore`** pasca Copy Warna ala *Pocket Grade / CopyCat*.

### Fixed (Perbaikan Bug)
- **Pencegahan Double-CST pada Node 01 & Node 11:** Saat efek native ResolveFX CST aktif dari generator `.drx`, engine tidak lagi menumpuk file `.cube` CST di Node 01/11.
- **Simetri Gamma `sRGB` pada Copy Preset Photo Album:** Memperbaiki simulator pipeline DWG (`out_srgb=True`) agar mendekode sumber still menggunakan kurva `sRGB` yang simetris dengan output `CST OUT sRGB`.

---

## [1.2.0] - 2026-12-09

### Ringkasan Rilis (`CutFlow Studio v1.2.0` - Dual Sync Photo Album/Timeline, DWG Pipeline-Aware Copy Preset & Compact AntiSlop Darkroom UI)
Rilis `v1.2.0` menyelesaikan tiga masalah utama hasil penggunaan nyata: pilihan sinkronisasi eksplisit antara **Photo Album** dan **Video Timeline**, perombakan menyeluruh algoritma warna **Copy Preset** berbasis simulasi eksak DaVinci Wide Gamut (DWG), serta desain ulang antarmuka ringkas berstandar **AntiSlop** agar seluruh kontrol tampil utuh pada ukuran jendela plugin terkecil (`395 x 435 px`, minimum `360 x 405 px`).

### Added (Fitur Baru)
- **Dual Sync Mode Selector (`Photo Album` | `Video Timeline` | `Album + Timeline`):**
  - Dropdown pilihan target sinkronisasi langsung di bar atas panel (`CmbSyncTarget`) berdampingan dengan tombol **`Sync`**.
  - **Mode `Photo Album`:** Mendeteksi dan memanggil API native `PhotoAlbum` DaVinci Resolve 21 (`CreatePhotoAlbumFromClips` / `CreatePhotoAlbum` / `AddPhotos` / `SetCurrentPhotoAlbum`) bila tersedia pada build Resolve yang dijalankan, menyiapkan *Photo Album Bin* khusus di Media Pool, serta menyusun *1-Frame-Per-Photo Still Album Strip* (`startFrame=0, endFrame=0` sehingga setiap foto berdurasi 1 frame still, bukan klip video 5 detik) dengan profil output otomatis **sRGB Gamma 2.2** dan navigasi ke *Photo Page*.
  - **Mode `Video Timeline`:** Membangun atau memperbarui timeline grading video berdurasi penuh (`CutFlow Timeline - <NamaFolder>`) dan membuka *Color Page*.
  - **Mode `Album + Timeline`:** Menyinkronkan container *Photo Album* (untuk foto still) sekaligus *Video Timeline* dalam satu klik.
- **Tombol Audisi Cepat `Top-3 Match Copy Preset` (`Tab LUT`):**
  - Tiga tombol interaktif (`BtnMatch1`, `BtnMatch2`, `BtnMatch3`) memungkinkan pengguna mencoba langsung 3 kandidat LUT bawaan terdekat hasil analisis Copy Preset ke Node 12 hanya dengan 1 klik.
- **Dokumen Arah Desain `DESIGN.md`:**
  - Mendokumentasikan token palet warna darkroom netral, tabel hasil pengukuran rasio kontras WCAG 2.2 AA/AAA, pengaturan *Three Dials* (`ENERGY 1 / RHYTHM 2 / MOTION 1`), serta alasan satu baris untuk setiap keputusan visual.

### Fixed & Changed (Perbaikan Bug & Peningkatan Kualitas)
- **Perombakan Total Mesin Warna `Copy Preset` (`src/color_engine/copy_param_solver.py`):**
  - **True Clean Base Frame Capture:** `export_clean_source_still` kini menonaktifkan sementara **seluruh node grading (`N02` s/d `N10` dan `N12`)** dan hanya menyisakan `N01 (CST_IN)` serta `N11 (CST_OUT)`, sehingga menjalankan Copy Preset berulang kali tidak pernah menumpuk (*double-apply*) grade sebelumnya.
  - **Exact Vectorized DWG Forward Simulator (`simulate_dwg_pipeline_np`):** Mensimulasikan matematika eksak Node `01` hingga `11` di ruang **DaVinci Wide Gamut / DaVinci Intermediate** sebelum menghitung Node 09 (`8-Ch HSL`), Node 10 (`4-Zone Tone`), dan Node 12 (`Residual .cube`). Menghapus bug kurva Tone yang sebelumnya teraplikasi dua kali di Node 10 dan Node 12.
  - **Illuminant-Weighted White Balance & Composition-Safe Exposure:** Estimasi `Temp` dan `Tint` kini memprioritaskan piksel mendekati netral (*achromatic weighting*) agar objek berwarna dominan (daun hijau, pakaian, close-up kulit) tidak merusak White Balance, serta membatasi pergeseran eksposur akibat perbedaan latar gelap/terang antar komposisi foto.
  - **Ekstraksi Otomatis 8-Channel HSL (`Node 09`) & Vibrance (`Node 10`):** Copy Preset kini mengisi nilai `Hue`, `Sat`, dan `Lum` per kanal warna di Node 09 beserta `Vibrance` di Node 10.
  - **Monotonic PCHIP Filmic Residual & 3D Lattice Smoothing (Tanpa Matriks Kovarians MKL):** Mengganti transfer kovarians 2x2 MKL dan pencocokan CDF penuh (yang kerap memicu pecah warna/clipping pada sudut LUT) dengan kurva monotonik PCHIP 5-titik, *3-zone filmic split-toning* terikat, *Bayesian-shrunk 8-sector hue warper*, kompresi gamut halus, serta penghalusan kisi 3D (`33x33x33`).
  - **LUT-Aware Parameter Compensation (`Mode Auto-Match 101 LUT`):** Saat memasangkan hasil Copy Preset dengan salah satu dari 101 LUT bawaan di Node 12, parameter `N03-N10` dikompensasi otomatis terhadap karakter kontras dan saturasi LUT terpilih agar hasil akhir tidak berlebihan (*overcooked*).
- **Koreksi Presisi `CutFlow_System` CST LUTs (`src/color_engine/system_luts.py`):**
  - Memperbaiki diskontinuitas bayangan 2,5% pada kurva `Rec.709 Gamma 2.4` menjadi kurva murni **ITU-R BT.1886 (`2.4` power law)** berstandar DaVinci Resolve serta memperbarui matriks invers eksak `_MAT_DWG_TO_REC709` (galat roundtrip netral turun dari `0.0247` menjadi `1.9e-8`).
- **Compact Darkroom Console UI dengan Aturan AntiSlop (`src/ui/panel_app.py`):**
  - Ukuran jendela diperkecil dari `550 x 860 px` menjadi **`395 x 435 px`** (ukuran minimum **`360 x 405 px`**) dengan tata letak 5 tab ringkas (`Setup`, `Primary`, `Tone/HSL`, `LUT`, `Batch`) dan maksimum 8 baris per tampilan sehingga tidak ada elemen yang terpotong pada layar kecil.
  - Menghapus banner teks panjang, menghapus dekorasi garis samping berwarna, menyatukan dua tombol performa menjadi satu sakelar **`60fps: OFF/ON`**, serta membatasi palet ke abu-abu netral darkroom (`#16171A` / `#202227`) + 1 aksen fokus **Tungsten Amber (`#F5A524`)** yang seluruhnya terverifikasi lulus kontras WCAG 2.2 AA/AAA.

---

## [1.1.0] - 2026-12-08

### Ringkasan Rilis (`CutFlow Studio v1.1.0` - Dark Studio QSS, Photo Album Sync & Complete 12-Node Engine)
- Menambahkan generator otomatis 5 Master Template `.drx` dalam 1 klik via `timeline.GrabStill()` + `ExportStills(..., "drx")`.
- Menambahkan 11 System Color Science `.cube` LUTs (`CST_IN` 7 profil kamera ke DWG, `CST_OUT` DWG ke Rec.709 & Photo sRGB, serta fallback `Halation` & `Soft Glow`).
- Menghubungkan **Node 09 (`8-Channel HSL + Skin Protect`)** dan **Node 10 (`4-Zone Tone Recovery + Vibrance`)** secara aktif ke klip terpilih, dilengkapi *Active Clip UID Guard*.

---

## [1.0.0] - 2026-12-08

- Rilis awal arsitektur 12-Node Atomic, pasangan Slider + Manual Numeric Input berstandar DaVinci Resolve, pengindeks 101 Built-in `LUT CutFlow` (13 kategori), Parametric Copy Preset Oklab awal, 3 DWG DCTL Shaders, single-file bundler, dan auto-installer Resolve 21 Studio.
