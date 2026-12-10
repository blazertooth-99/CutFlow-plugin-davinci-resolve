# CutFlow Studio - Feature & Update Tracker

Dokumen pelacak status pembangunan fitur **CutFlow Studio** hingga versi **`v1.3.2`**.

---

## Status Legenda
- `[x]` **Implemented (`v1.3.2`)** - Sudah dibangun di repositori, terbundel dalam `dist/CutFlow_Panel.py`, teruji otomatis, dan terpasang ke DaVinci Resolve 21 Studio
- `[ ]` **Planned (`v1.4.0+`)** - Dijadwalkan untuk iterasi pengembangan berikutnya

---

## 1. Core Pipeline, True Native Photo Album vs Timeline & Native CST `.drx` Generator
- [x] **Crash-Free Photo Album Automation di Thumbnail & List View (`v1.3.2`):** Bebas *force close* (tanpa `VK_ESCAPE` pada `QDialog` dan tanpa geser jendela ke luar layar `-3200`), mendukung `mediaPoolClipThumbViewWidget` (Thumbnail View) & `mediaPoolClipView` (List View), seleksi foto otomatis bila belum diseleksi, serta aktivasi/pembukaan `Open Album` otomatis hingga langsung siap grading
- [x] **True Native DaVinci Resolve `Photo Album` vs `Timeline` (`v1.3.1`):** Pilihan eksplisit **`Photo Album`** (`+ Photo Album` / `+ Tambah Foto` yang menghasilkan objek `Sm2MpPhotoAlbumClip` asli berikon tumpukan foto via `Create New Photo Album Using Selected Clips...` / `Add Photo(s) to Album`, bukan Timeline) dan **`Timeline`** (`+ Timeline` yang menghasilkan `Sm2Timeline` standar)
- [x] **Native ResolveFX `CST IN` (Node 01) & `CST OUT` (Node 11) (`v1.3.0`):** Generator `.drx` murni Python (`drx_builder.py`) memasang efek asli `com.blackmagicdesign.resolvefx.colorspacetransformv2` untuk 10 profil kamera dan 3 profil output tanpa `Alt+S` manual
- [x] **Node Label Otomatis di Seluruh 12 Node (`v1.3.0`):** Menampilkan label jelas (`CST IN`, `DENOISE (NR)`, `WHITE BALANCE`, `EXPOSURE`, `CONTRAST`, `SATURATION`, `HALATION`, `GLOW`, `HSL COLOR`, `TONE`, `CST OUT`, `CREATIVE LUT`) langsung pada Node Graph DaVinci Resolve
- [x] **Selection-First Workflow tanpa Generate Folder (`v1.3.0` - `v1.3.1`):** Mengikuti flow manual *import foto -> select di Media Pool -> pilih Photo Album atau Timeline -> input nama -> Create / Add* tanpa membuat folder baru di Media Pool
- [x] **Standarisasi Nama `CutFlow_xxxxxx.cube` (`v1.3.0`):** Seluruh 101 LUT bawaan dan LUT simpanan pengguna memakai awalan `CutFlow_`
- [x] **Beginner-Friendly UI, Tab 4 (`LUT`) Simple, `Before/After` & `Restore` (`v1.3.0`):** Menu ramah pemula, *live-apply* LUT & 8-Ch HSL, perbandingan `Before/After`, serta `Restore` 1-klik ala *Pocket Grade / CopyCat*
- [x] **11 Pre-baked System Color Science `.cube` LUTs (`v1.2.0` BT.1886):** `CST_IN` (7 profil kamera ke DWG/DI), `CST_OUT` (`Rec.709 BT.1886 2.4` & `Photo sRGB 2.2` dengan invers matriks 6-desimal presisi), serta fallback kurva `Halation` & `Soft Glow`
- [x] Auto-deteksi metadata kamera klip (`Camera Type` / `Gamma Notes`) dengan pilihan profil kamera manual

## 2. Compact AntiSlop Darkroom UI & Dual-Editing (`Plugin <-> Node Grade`)
- [x] **Compact Darkroom Console UI (`v1.2.0`):** Ukuran jendela ringkas **`395 x 435 px`** (minimum **`360 x 405 px`**) dalam 5 tab fokus (`Setup`, `Primary`, `Tone/HSL`, `LUT`, `Batch`) tanpa elemen terpotong
- [x] **AntiSlop Design & WCAG 2.2 Verification (`v1.2.0`):** Palet abu-abu netral darkroom (`#16171A` / `#202227`) + 1 aksen fokus Tungsten Amber (`#F5A524`), kontras teks terukur `6.71:1` s/d `16.29:1`, fokus keyboard `:focus`, dan state `:disabled` lengkap (terdokumentasi di `DESIGN.md`)
- [x] **Auto-Sync Guard:** Checkbox `[x] Auto` membaca perpindahan klip/album secara live tanpa menimpa klip lain (*UID guard*)
- [x] Pasangan **Slider + Manual Numeric Input (`LineEdit`)** tersinkronisasi dua arah dengan skala standar DaVinci (`Temp 0`, `Tint 0.0`, `Exp +0.00`, `Contrast 1.000`, `Pivot 0.336`, `Saturation 50.00`)
- [x] Kontrol penuh **12 Node (`N01..N12`):** Termasuk `N03-N06` Live CDL, **8-Channel HSL Mixer (`N09`)**, dan **Tone Recovery + 4-Zone Baker (`N10`)**
- [x] Tombol `[R]` (*Reset per parameter*) dan checkbox `Kunci` (*Dual-Edit Manual Node Protection*)
- [x] Penyimpanan & pemulihan state parameter per klip via `SetMetadata("CutFlow_State_v1")` + cache lokal `UniqueId`

## 3. DWG Pipeline-Aware Copy Preset Engine (`v1.2.0`)
- [x] Pemilih foto referensi eksternal (`JPG`, `JPEG`, `PNG`)
- [x] **True Clean Base Frame Capture (`v1.2.0`):** Menonaktifkan sementara seluruh node grading (`N02..N10` & `N12`), menyisakan hanya `N01/N11 CST` saat memotret frame dasar agar tidak terjadi *double-grade*
- [x] **Illuminant-Weighted WB & Composition-Safe Exposure (`v1.2.0`):** Tahan terhadap bias objek berwarna dominan dan perbedaan rasio latar gelap/terang
- [x] **Exact Vectorized DWG Forward Simulator (`v1.2.0`):** Mensimulasikan Node `01..11` di ruang DWG/DI sebelum menghitung Node 09 (`8-Ch HSL`), Node 10 (`4-Zone Tone` + `Vibrance`), dan Node 12 (`Residual .cube`)
- [x] **Monotonic PCHIP Filmic Residual + 3D Lattice Smoothing (`v1.2.0`):** Bebas pecah warna kovarians MKL, bebas clipping gamut, dan halus pada gradasi langit/kulit
- [x] **Oklab 64-Patch LUT Matcher + LUT-Aware Compensation (`v1.2.0`):** Mencocokkan 101 LUT bawaan di ruang persepsi Oklab, menyediakan 3 tombol audisi cepat `Top-3 Match` di Tab LUT, serta mengkompensasi `N03-N10` otomatis saat memakai LUT bawaan
- [x] Fitur **Simpan `.cube` Permanen** dari hasil Copy Preset

## 4. Built-in LUT Library & DCTL Shaders
- [x] Pengindeks otomatis **13 Kategori / 101 `.cube` LUT** dari `LUT CutFlow` dengan pengecekan keterbacaan path otomatis
- [x] Parser `.cube` tahan ukuran campuran (`16^3`, `32^3`, `33^3`, `64^3`) & nilai domain negatif (`rfckid_insta2.cube`)
- [x] Tombol navigasi cepat `< Prev` dan `Next >` langsung pada klip/foto aktif
- [x] Shader GPU `CutFlow_07_Halation_DWG.dctl` (Node 07), `CutFlow_09_HSL_8Ch_DWG.dctl` (Node 09), dan `CutFlow_10_Tone_DWG.dctl` (Node 10)

## 5. Batch Post-Production, Performance & Tooling
- [x] **1-Button Toggle `60fps: OFF/ON` (`v1.2.0`):** Mematikan/memulihkan `N02 NR`, `N07 Halation`, dan `N08 Glow` di seluruh timeline maupun Photo Album dalam 1 tombol ringkas
- [x] **Selective Batch Sync:** Menyalin grup node terpilih ke *Semua Klip/Foto*, *Video Track 1*, *Kamera Sama*, atau *Flagged Clips*
- [x] Preset Manager CutFlow (`.json` Save / Load / Delete dengan proteksi *empty state*)
- [x] Panel **Inspeksi 12-Node & Sistem** di Tab Batch
- [x] Single-File Bundler (`tools/build_single_file.py`) & Cross-Platform Installer (`tools/install_resolve21.py` / `.ps1`)

## 6. Backlog Rilis Berikutnya (`v1.3.0+`)
- [ ] Parser XML `.drx` untuk membaca balik nilai internal OFX/Color Wheels dari still Gallery yang diedit murni tanpa plugin
- [ ] Generator Fusion Macro *Before / After Animated Split Wipe* otomatis
- [ ] Ekstraktor *K-Means 8-Swatch Dominant Colour Palette Strip* ke file JPG portofolio
