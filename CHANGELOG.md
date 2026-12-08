# Changelog & Release Notes - CutFlow Studio

Seluruh perubahan penting, perbaikan bug, pembaruan mesin warna, dan perombakan antarmuka pada proyek **CutFlow Studio** didokumentasikan pada file ini.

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
