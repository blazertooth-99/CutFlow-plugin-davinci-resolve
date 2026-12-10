# CutFlow Studio v1.3.2 - Plugin Color Grading 12-Node CST, Native Photo Album & CopyCat Preset untuk DaVinci Resolve 21 Studio

**CutFlow Studio** adalah plugin konsol *color grading*, *Photo Album workflow*, dan *CopyCat reference matcher* berbasis **12-Node Berlabel + Native ResolveFX Color Space Transform (CST)** untuk **DaVinci Resolve 21 Studio** (Windows & macOS, mendukung **Photo Page / Photo Album** maupun **Color Page / Video Timeline**).

CutFlow merakit otomatis struktur **12-Node DaVinci Wide Gamut** lengkap dengan efek asli **`CST IN` (Node 01)**, **`CST OUT` (Node 11)**, serta **Label Nama Fungsi di tiap Node** hanya dalam **1 klik** pada panel ringkas **`405 x 455 px`** yang ramah bagi pemula maupun profesional.

---

## Fitur Utama CutFlow Studio `v1.3.2`

1. **Native ResolveFX `CST IN` & `CST OUT` + Label 12-Node Otomatis (Tanpa `Alt+S` Manual):**
   - Generator `.drx` murni Python (`drx_builder.py`) langsung memasang efek asli **ResolveFX `Color Space Transform`** di **Node 01 (`CST IN`)** dan **Node 11 (`CST OUT`)**, **Motion Effects Spatial NR** di **Node 02 (`DENOISE (NR)`)**, **ResolveFX Halation** di **Node 07 (`HALATION`)**, serta **ResolveFX Glow** di **Node 08 (`GLOW`)**.
   - Seluruh 12 node otomatis memiliki **Node Label** jelas di *Node Graph* DaVinci Resolve (`CST IN`, `DENOISE (NR)`, `WHITE BALANCE`, `EXPOSURE`, `CONTRAST`, `SATURATION`, `HALATION`, `GLOW`, `HSL COLOR`, `TONE`, `CST OUT`, `CREATIVE LUT`).
2. **Pilihan Eksplisit `Photo Album` Asli vs `Timeline` (Tanpa Generate Folder Baru):**
   - Sama seperti menu klik kanan DaVinci Resolve, Anda bebas memilih menambah **`Photo Album`** atau **`Timeline`** dari media yang sudah dipilih di Media Pool:
     - **`Photo Album` (`+ Photo Album` / `+ Tambah Foto`):** Menghasilkan objek **Photo Album asli DaVinci Resolve 21 (`Sm2MpPhotoAlbumClip` berikon tumpukan foto, bukan Timeline)** melalui workflow native `Create New Photo Album Using Selected Clips...` / `Add Photo(s) to Album` dengan output otomatis **Foto sRGB**.
     - **`Timeline` (`+ Timeline`):** Menghasilkan **Timeline** standar DaVinci Resolve (`CreateTimelineFromClips` / `AppendToTimeline`).
3. **Copy Preset ala *CopyCat / Pocket Grade* + `Before/After` & `Restore`:**
   - Ekstrak warna dari foto referensi (`JPG / JPEG / PNG`) menjadi resep parameter nyata di Node `03..10` + `CutFlow_Copy_xxx.cube` di Node `12` yang **langsung bisa di-tweak** lewat slider!
   - Dilengkapi tombol **`Before/After`** (membandingkan gambar asli kamera yang sudah ternormalisasi CST vs hasil grade) serta tombol **`Restore`** 1-klik untuk kembali ke warna sebelum Copy Preset.
4. **101 Koleksi LUT Standar `CutFlow_xxxxxx.cube` & Tab ke-4 (`LUT`) Super Simple:**
   - Seluruh **101 LUT bawaan** (13 kategori) dan seluruh LUT simpanan pengguna distandarisasi dengan template nama **`CutFlow_xxxxxx.cube`** (misal `CutFlow_Fuji_Classic_Neg.cube`, `CutFlow_Cyber_Neon_Night.cube`) agar langsung mudah dikenali.
   - **Tab ke-4 (`LUT`)** dirancang ulang jauh lebih simpel: pilih kategori ramah pemula, klik nama LUT untuk *live preview* langsung ke Node 12, coba 3 rekomendasi terdekat Copy Preset, atau ketik nama untuk **menyimpan racikan warna Anda menjadi file `CutFlow_NamaAnda.cube`**.
5. **Menu Sederhana & Ramah Pemula (WCAG 2.2 AAA Darkroom UI):**
   - Pilihan menu kamera, output, 8 warna HSL (otomatis *live-apply* saat digeser), serta *Batch Sync* (`Salin ke Semua`) ditulis dengan bahasa yang mudah dipelajari pengguna baru.

---

## Syarat Sistem

- **DaVinci Resolve 21 Studio** (Windows 10/11 atau macOS, installer resmi Blackmagic Design non-App Store).
- **Python 3.10+** beserta paket `numpy` dan `pillow` (`python -m pip install numpy pillow`).

---

## Instalasi Cepat

### Windows (PowerShell)
```powershell
git clone https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve.git
cd CutFlow
python -m pip install numpy pillow
powershell -ExecutionPolicy Bypass -File ".\tools\install_resolve21.ps1"
```

### macOS / Lintas Platform (Terminal)
```bash
git clone https://github.com/blazertooth-99/CutFlow-plugin-davinci-resolve.git
cd CutFlow
python3 -m pip install numpy pillow
python3 tools/install_resolve21.py
```

### Membuka CutFlow di DaVinci Resolve 21 Studio
1. Buka **DaVinci Resolve 21 Studio** (jika Resolve sudah terbuka saat install, klik **Project Settings -> Color Management -> Lookup Tables -> `Update Lists`** atau restart Resolve 1x).
2. Buka menu **Workspace -> Scripts -> Utility -> `CutFlow_Panel`** (atau **Scripts -> Color -> `CutFlow_Panel`**).
3. Untuk foto: **Import foto -> pilih (select) foto di Media Pool -> ketik nama Photo Album di bar atas -> klik `+ Buat Album`**.
4. Di tab **`Setup`**, pilih **`Kamera`** dan **`Output`**, lalu klik **`Pasang 12-Node + CST Berlabel`**.

---

## Ringkasan Pembaruan `v1.3.1` (2026-12-10)
- **True Native `Photo Album` vs `Timeline`:** Memperbaiki fitur tambah **Photo Album** agar benar-benar membuat objek **Photo Album asli DaVinci Resolve (`Sm2MpPhotoAlbumClip`)** dan bukan Timeline, lengkap dengan pilihan dropdown **`Photo Album`** atau **`Timeline`** seperti bawaan DaVinci Resolve.
- **CST In & CST Out Asli + Label 12-Node (`v1.3.0`):** Node 01 (`CST IN`) dan Node 11 (`CST OUT`) memasang efek native ResolveFX `Color Space Transform` otomatis beserta label fungsi lengkap di ke-12 node.
- **Template Nama `CutFlow_xxxxxx.cube` (`v1.3.0`):** Seluruh 101 LUT bawaan dan LUT simpanan pengguna memakai awalan `CutFlow_`.
- **UI Ramah Pemula & Tab 4 (`LUT`) Simple (`v1.3.0`):** Dropdown sederhana, *auto-live* HSL & LUT, sakelar **`Before/After`**, tombol **`Restore`** CopyCat, dan **Simpan LUT `CutFlow_xxxxxx.cube`**.

Lihat riwayat lengkap rilis (`v1.0.0` s/d `v1.3.1`) di [CHANGELOG.md](./CHANGELOG.md).
