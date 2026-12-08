# CutFlow Studio v1.2.0 - Plugin Color Grading 12-Node, Photo Album & Copy Preset untuk DaVinci Resolve 21 Studio

**CutFlow Studio** adalah plugin konsol *color grading*, *PowerGrade builder*, dan *batch post-production* berbasis **12-Node Atomic DaVinci Wide Gamut (DWG)** untuk **DaVinci Resolve 21 Studio** (Windows & macOS, mendukung **Photo Page / Photo Album** maupun **Color Page / Video Timeline**).

CutFlow memangkas perakitan manual 12 node berulang (`CST In -> NR -> WB -> Exposure -> Contrast -> Saturation -> Halation -> Glow -> 8-Ch HSL -> Tone -> CST Out -> Creative LUT`) menjadi satu panel darkroom ringkas berukuran **`395 x 435 px`** yang tetap 100% terbuka untuk diedit ulang langsung di *Node Graph* DaVinci Resolve.

---

## Fitur Utama CutFlow Studio `v1.2.0`

1. **Dual Sync Mode (`Photo Album` | `Video Timeline` | `Album + Timeline`):**
   - Pilih langsung target container yang ingin dibuat dari Media Pool:
     - **`Photo Album`:** Mendukung API native `PhotoAlbum` Resolve 21, menyiapkan *Photo Album Bin* khusus, serta membangun *1-Frame-Per-Photo Still Strip* (`startFrame=0, endFrame=0` sehingga navigasi panah kiri/kanan berpindah foto per-frame, bukan klip video 5 detik) dengan profil warna **sRGB Gamma 2.2**.
     - **`Video Timeline`:** Membangun atau memperbarui timeline grading video berdurasi klip penuh di **Color Page** dengan ruang output **Rec.709 BT.1886 Gamma 2.4**.
     - **`Album + Timeline`:** Menyinkronkan keduanya sekaligus dalam satu klik.
2. **Arsitektur Baku 12-Node Atomic + Auto-Generator `.drx` 1-Klik:**
   - Setiap parameter terisolasi di nodenya masing-masing (`N01 CST_IN`, `N02 NR`, `N03 WB`, `N04 Exposure`, `N05 Contrast`, `N06 Saturation`, `N07 Halation`, `N08 Glow`, `N09 8-Ch HSL`, `N10 Tone`, `N11 CST_OUT`, `N12 Creative LUT`).
   - Dilengkapi **11 Pre-baked System Color Science `.cube` LUTs** (7 kamera LOG/Rec.709 ke DWG, DWG ke Rec.709/sRGB, Halation & Soft Glow) dan **3 GPU DWG DCTL Shaders**.
   - Tombol **`Simpan .drx`** mengekspor ke-5 Master Template `.drx` secara otomatis cukup 1 kali, sehingga klip/foto berikutnya terbentuk 12 node penuh dalam 1 klik tanpa menekan `Alt+S` manual.
3. **DWG Pipeline-Aware Copy Preset (`JPG / JPEG / PNG`):**
   - Memotret frame dasar bersih (*True Clean Base Capture* dengan bypass `N02..N10` & `N12` sementara agar tidak pernah menumpuk grade lama).
   - Mengekstrak warna foto referensi ke angka parameter nyata di seluruh node: **White Balance** tahan bias objek berwarna, **Exposure & Matte Offset** tahan perbedaan komposisi gelap/terang, **Contrast**, **Saturation**, **8-Channel HSL (`N09`)**, serta **4-Zone Tone & Vibrance (`N10`)**.
   - Mensimulasikan matematika eksak DWG Node `01..11` sebelum mencetak **Filmic PCHIP Residual `.cube` LUT (`33x33x33`)** yang bebas pecah warna dan bebas kurva ganda, atau mencocokkan otomatis dengan **101 LUT bawaan** lengkap dengan kompensasi kontras/saturasi dan **3 tombol audisi cepat `Top-3 Match`**.
4. **101 Built-in `LUT CutFlow` (13 Kategori):**
   - Terindeks otomatis di Node 12 (sesudah `CST_OUT`): *Dark Aesthetic, Dazzcam Inspired, Fuji Film Inspired, Digicam, Moody Grain, Cozy Cafe, Retro, Vintage, Portrait Preset, Landscape, Travel, Cinematic Viral,* dan *ThreadLUT*.
5. **Compact Darkroom Console UI (Standar AntiSlop & WCAG 2.2 AAA):**
   - Dirancang dengan ukuran ringkas **`395 x 435 px`** (ukuran minimum **`360 x 405 px`**) dalam 5 tab fokus (`Setup`, `Primary`, `Tone/HSL`, `LUT`, `Batch`) agar seluruh kontrol tampil utuh tanpa terpotong pada jendela terkecil.
   - Menggunakan permukaan abu-abu netral darkroom (`#16171A` / `#202227`) agar tidak menggeser adaptasi mata colorist, dipadukan dengan 1 aksen fokus **Tungsten Amber (`#F5A524`)**, pasangan **Slider + Input Angka Manual**, proteksi **`Kunci` per-node** (*Dual-Editing*), sakelar performa **`60fps: OFF/ON`**, dan **Selective Batch Sync**.

---

## Syarat Sistem

- **DaVinci Resolve 21 Studio** (Windows 10/11 atau macOS, installer resmi Blackmagic Design non-App Store agar akses *Fusion UIManager Scripting* dan *DCTL* terbuka penuh).
- **Python 3.10+** terpasang di sistem beserta pustaka `numpy` dan `pillow` (digunakan oleh mesin analisis gambar *Copy Preset*).

---

## Cara Install Menggunakan AI Agent (Gemini, Claude, dan OpenCode)

Anda dapat meminta AI coding agent favorit Anda untuk meng-clone repositori ini, memasang dependensi Python (`numpy` & `pillow`), mem-bundle plugin, dan menyalin seluruh 101 LUT, 11 System LUT, 3 DCTL shader, serta script panel langsung ke folder DaVinci Resolve 21 Studio secara otomatis.

### 1. Install Menggunakan Gemini (Gemini CLI / Google Antigravity)

Jalankan `gemini` di terminal (atau buka panel chat **Google Antigravity**), lalu tempelkan prompt berikut:

```text
Tolong clone dan install plugin CutFlow Studio untuk DaVinci Resolve 21 Studio dari https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve.git dengan langkah berikut:
1. Clone repo https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve.git ke folder lokal CutFlow dan masuk ke direktori tersebut.
2. Deteksi executable Python 3 utama di sistem yang dipakai DaVinci Resolve, lalu pastikan paket numpy dan pillow terpasang (`python -m pip install numpy pillow`).
3. Jalankan installer otomatis: pada Windows jalankan `python tools/install_resolve21.py` (atau `powershell -ExecutionPolicy Bypass -File .\tools\install_resolve21.ps1`; jalankan dengan izin Administrator bila C:\ProgramData memerlukan akses tulis), dan pada macOS jalankan `python3 tools/install_resolve21.py`.
4. Periksa file `dist/install_report.json` dan pastikan CutFlow_Panel.py, 11 System LUTs, 3 DCTL shaders, serta 101 LUT CutFlow berhasil terpasang tanpa warning.
```

### 2. Install Menggunakan Claude (Claude Code)

Jalankan `claude` di terminal Anda, lalu tempelkan prompt berikut:

```text
Clone https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve.git and install CutFlow Studio v1.2.0 into my local DaVinci Resolve 21 Studio installation:
1. Run `git clone https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve.git CutFlow` and `cd CutFlow`.
2. Verify Python 3.10+ is available and install image solver dependencies with `python -m pip install numpy pillow` (or `python3 -m pip install numpy pillow` on macOS).
3. Run `python tools/install_resolve21.py` (on Windows you may also use `powershell -ExecutionPolicy Bypass -File .\tools\install_resolve21.ps1`).
4. Read `dist/install_report.json` to confirm `CutFlow_Panel.py`, 11 System CST/FX LUTs, 3 DWG DCTLs, and all 101 built-in `.cube` LUTs (13 categories) are deployed with zero warnings, then show me where the script appears in DaVinci Resolve's Workspace -> Scripts menu.
```

### 3. Install Menggunakan OpenCode (`opencode`)

Jalankan `opencode` di terminal Anda, lalu tempelkan prompt berikut:

```text
Tolong install plugin DaVinci Resolve 21 Studio dari repo https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve.git:
1. Clone repositori tersebut ke folder `CutFlow` dan masuk ke dalamnya.
2. Install dependensi Copy Preset pada Python 3 sistem: `python -m pip install numpy pillow` (`python3` di macOS).
3. Eksekusi `python tools/install_resolve21.py` untuk mem-bundle `dist/CutFlow_Panel.py` dan men-deploy script panel, 11 System LUTs, 3 file DCTL, serta 101 file `.cube` LUT ke direktori Support/Fusion DaVinci Resolve.
4. Verifikasi hasil instalasi dari output terminal dan `dist/install_report.json`, lalu laporkan status akhirnya.
```

---

## Instalasi Manual (Tanpa AI Agent)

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

### Membuka CutFlow di DaVinci Resolve 21 Studio
1. Buka **DaVinci Resolve 21 Studio** (jika Resolve sudah terbuka saat proses install, restart 1x atau klik **Project Settings -> Color Management -> Lookup Tables -> `Update Lists`**).
2. Klik menu atas **Workspace -> Scripts -> Utility -> `CutFlow_Panel`** (tersedia juga di **Workspace -> Scripts -> Color -> `CutFlow_Panel`**).
3. Pilih **`Photo Album`** atau **`Video Timeline`** pada bar atas, klik **`Sync`**, lalu klik **`Terapkan 12-Node`** di tab **`Setup`**.

---

## Changelog Versi Terbaru (`v1.2.0` - 2026-12-09)

### Baru di `v1.2.0`
- **Pilihan Dual Sync (`Photo Album` | `Video Timeline` | `Album + Timeline`):** Pengguna kini dapat memilih secara eksplisit untuk men-generate **Photo Album** (mendukung API native `PhotoAlbum` Resolve 21, *Photo Album Bin*, serta *1-Frame Still Strip* berprofil sRGB Gamma 2.2) atau **Video Timeline** berdurasi penuh di Color Page.
- **Tombol Audisi Cepat `Top-3 Match` Copy Preset:** 3 tombol interaktif di tab **`LUT`** untuk langsung mencoba 3 kandidat LUT bawaan terdekat hasil analisis referensi dalam 1 klik.
- **Spesifikasi Desain `DESIGN.md`:** Dokumentasi palet darkroom netral, rasio kontras WCAG 2.2 AA/AAA terukur, serta alasan desain satu baris (*AntiSlop*).

### Perbaikan Bug & Peningkatan di `v1.2.0`
- **Perombakan Total Mesin Warna `Copy Preset` (DWG Pipeline-Aware):**
  - *True Clean Base Capture:* Membypass sementara seluruh node grading (`N02..N10` & `N12`) saat memotret frame sumber sehingga menjalankan Copy Preset berulang kali tidak lagi menumpuk grade lama.
  - *Exact DWG Forward Simulator:* Mensimulasikan Node `01..11` secara eksak di ruang DaVinci Wide Gamut / Intermediate sehingga kurva Tone Node 10 dan Residual LUT Node 12 tidak lagi teraplikasi ganda.
  - *Illuminant-Weighted WB & Composition-Safe Exposure:* Mencegah warna objek dominan merusak White Balance dan mencegah referensi berlatar gelap menggelapkan video terang secara ekstrem.
  - *Ekstraksi 8-Channel HSL (`N09`) + PCHIP Filmic Residual (`N12`):* Mengisi nilai 8 kanal HSL & Vibrance secara otomatis, mengganti matriks kovarians MKL (penyebab pecah warna/clipping) dengan kurva monotonik PCHIP 5-titik + *3-zone split-toning* + *3D lattice smoothing*, serta menambahkan kompensasi kontras otomatis saat dipasangkan dengan 101 LUT bawaan.
- **Presisi `CutFlow_System` CST LUTs:** Memperbaiki kurva `Rec.709 Gamma 2.4` ke standar murni **ITU-R BT.1886** dan matriks invers 6-desimal `_MAT_DWG_TO_REC709` (galat roundtrip netral turun ke `1.9e-8`).
- **UI Ringkas & User-Friendly Berstandar AntiSlop:** Ukuran panel dipangkas dari `550 x 860 px` menjadi **`395 x 435 px`** (minimum **`360 x 405 px`**) dalam 5 tab bersih tanpa teks bertele-tele dan tanpa elemen terpotong.

Lihat riwayat rilis selengkapnya (`v1.0.0` s/d `v1.2.0`) di [CHANGELOG.md](./CHANGELOG.md).

---

## Struktur Direktori Repositori

```text
CutFlow/
├── README.md                            # Dokumentasi utama, instalasi AI Agent & changelog v1.2.0
├── DESIGN.md                            # Arah desain AntiSlop, palet darkroom & kontras WCAG 2.2
├── CHANGELOG.md                         # Riwayat lengkap rilis v1.0.0 - v1.2.0
├── INSTALLATION_GUIDE.md                # Panduan alur penggunaan di DaVinci Resolve 21 Studio
├── Architecture.md                      # Arsitektur teknis 12-Node DWG & Copy Preset Solver
├── FEATURE_TRACKER.md                   # Matriks status fitur v1.2.0
├── BUILD_LOG.md                         # Catatan build, verifikasi tes & deployment
├── SPEC.md / GOALS.md                   # Spesifikasi awal & sasaran produk
├── LUT CutFlow/                         # 13 Kategori / 101 Built-in Rec.709 .cube LUTs
├── assets/
│   ├── dctl/                            # 3 GPU Shader DCTL (Halation N07, 8-Ch HSL N09, Tone N10)
│   └── master_templates/                # Spesifikasi 5 Master Template 12-Node (.drx)
├── src/
│   ├── core/                            # Constants, Oklab LUT Catalog, & Dual-Sync Resolve Bridge
│   ├── color_engine/                    # System BT.1886/DWG LUT Builder & Copy Preset Solver v1.2
│   └── ui/                              # Compact Darkroom Console UI (Fusion UIManager)
├── dist/
│   └── CutFlow_Panel.py                 # Single-file bundle siap pakai di DaVinci Resolve 21
└── tools/
    ├── build_single_file.py             # Bundler modular src/* -> dist/CutFlow_Panel.py
    ├── install_resolve21.py             # Cross-platform automated installer (Windows & macOS)
    └── install_resolve21.ps1            # One-click PowerShell launcher (Windows)
```
