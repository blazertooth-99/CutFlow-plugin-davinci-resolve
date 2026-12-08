# CutFlow Studio v1.2.0 - Product Goals & Release Scope

> **Project:** CutFlow Studio - All-in-One PowerGrade, Color Grading & Post-Production Plugin  
> **Target Host:** DaVinci Resolve 21 Studio (Photo Page & Color Page)  
> **Version:** `v1.2.0`

---

## 1. Visi Produk

Memangkas proses perakitan *node tree* manual 12 tahap dan *color matching* di **DaVinci Resolve 21 Studio** menjadi **alur kerja satu panel yang instan, terukur, dan tetap 100% terbuka untuk diedit ulang di Node Graph**.

Dalam alur kerja tradisional, setiap kali selesai menyusun *Photo Album* atau *Video Timeline*, editor/colorist harus mengulang langkah repetitif:
`CST In -> NR -> WB -> Exposure -> Contrast -> Saturation -> Halation -> Glow -> HSL -> Tone -> CST Out -> Creative LUT`.

**CutFlow v1.0.0** menyatukan pembuatan **PowerGrade**, **Color Grading**, dan **Post-Production** ke dalam satu panel native dengan standar angka DaVinci Resolve, **101 LUT bawaan (13 kategori)**, serta **Parametric Copy Preset** dari foto referensi (`JPG/JPEG/PNG`).

---

## 2. Target Skenario Pengguna

1. **Video Editor & Commercial Colorist (Color Page Timeline):**
   - Memasang struktur 12-Node DWG dalam 1 klik, mematikan efek berat (`NR`, `Halation`, `Glow`) di seluruh timeline saat editing agar *playback* stabil di **60fps**, lalu menyalakannya kembali sebelum ekspor di *Deliver Page*.
   - Menyalin parameter terpilih (*Selective Sync*, misal hanya `LUT + Halation + Glow + Contrast` tanpa menimpa `WB` & `Exposure` per klip) ke puluhan klip sekaligus.
2. **Photographer & Hybrid Shooter (DaVinci Resolve 21 Photo Page / Photo Album):**
   - Menerapkan grading konsisten berstandar ruang warna lebar (DWG → sRGB) pada ratusan foto di *Photo Album* menggunakan kombinasi *Slider + Input Angka Manual* dan katalog *Fuji / Dazzcam / Digicam / Portrait / Cafe LUT*.
3. **PowerGrade Designer & Look Creator:**
   - Mengambil satu foto/frame referensi (`JPG/JPEG/PNG`), mendekonstruksi warnanya melalui **Copy Preset** menjadi angka-angka parameter terpisah pada ke-12 node, menyempurnakannya lewat Plugin atau langsung di *Node Grade*, lalu menyimpannya sebagai template **PowerGrade (`.drx`)**, **Preset CutFlow (`.json`)**, atau **Permanent `.cube` LUT**.

---

## 3. Sasaran Utama & Kriteria Keberhasilan (`v1.0.0` KPIs)

| Sasaran | Target Metrik Keberhasilan (`v1.0.0`) |
| :--- | :--- |
| **Efisiensi Setup Node** | Pemasangan 12-Node Master Template ke klip/timeline selesai dalam **< 0,5 detik** (1 klik) |
| **Respon Real-Time Primary** | Latensi geser slider `WB`, `Exposure`, `Contrast`, dan `Saturation` **0 ms (live CDL per-node)** |
| **Presisi Kontrol Standar DaVinci** | **100% parameter utama** memiliki pasangan **Slider + Input Angka Manual** dengan titik netral asli DaVinci (`Contrast = 1.000`, `Saturation = 50.00`, `Pivot = 0.336`) |
| **Kompatibilitas 101 LUT Bawaan** | Seluruh **13 kategori / 101 file `.cube`** di `LUT CutFlow` terindeks otomatis di **Node 12 (Post-CST Out)**, mendukung ukuran grid `16^3`, `32^3`, `33^3`, hingga `64^3` serta domain negatif |
| **Parametric Copy Preset** | Dekomposisi referensi `JPG/JPEG/PNG` ke nilai parameter node + pengisian otomatis Slider UI + pencocokan LUT selesai dalam **< 1,5 detik** |
| **Keamanan Dual-Editing** | **0 kasus overwrite tidak sengaja** saat berpindah klip atau saat mengkombinasikan edit via Node Grade dengan edit via Plugin (`Per-Clip Metadata` + `Per-Node Lock`) |
| **Pemulihan Performa Timeline** | Tombol *Edit Mode (FX Off)* & *Render Mode (FX On)* memproses `NR`, `Halation`, dan `Glow` lintas track dalam **< 0,5 detik** |

---

## 4. Cakupan Fitur `CutFlow v1.0.0` (In-Scope)

- [x] **12-Node Atomic Pipeline Controller:** `CST_IN (1)` → `NR (2)` → `WB (3)` → `EXPOSURE (4)` → `CONTRAST (5)` → `SATURATION (6)` → `HALATION (7)` → `GLOW (8)` → `HSL (9)` → `TONE (10)` → `CST_OUT (11)` → `CREATIVE_LUT (12)`.
- [x] **5 Master Node Template Profiles (`.drx`):** *Full 12-Node Post-Prod*, *Photo Album sRGB*, *Fast Social 60fps*, *Analog Film Halation+Glow*, dan *Rec.709 Direct*.
- [x] **Dual-Input UI (Slider + Manual Numeric Box):** Sinkronisasi dua arah antara slider dan input teks angka menggunakan standar DaVinci Resolve.
- [x] **Parametric Copy Preset Engine:** Input `JPG/JPEG/PNG` → ekstraksi parameter `WB`, `Exposure`, `Contrast`, `Saturation`, estimasi `NR/Halation/Glow`, `8-Ch HSL`, `Tone` → auto-fill UI sliders + opsi *Match Top-3 Built-in LUT* atau *Bake Residual `.cube` LUT*.
- [x] **Dual-Editing Support:** Kontrol terisolasi per node, toggle `[Lock]` per node untuk melindungi koreksi manual di *Color Wheels*, penyimpanan state JSON di `clip.SetMetadata("CutFlow_State")`, dan *read-back* `clip.GetLUT(12)`.
- [x] **101 Built-in `LUT CutFlow` Browser:** Navigasi kategori (13 folder), pemilihan preset, tombol `< Prev` / `Next >` *live audition*, dan tombol *Save Permanent `.cube` LUT*.
- [x] **3 Custom DWG DCTL Shaders:** `CutFlow_07_Halation_DWG.dctl`, `CutFlow_09_HSL_8Ch_DWG.dctl`, dan `CutFlow_10_Tone_DWG.dctl`.
- [x] **Global 60fps Performance Toggle & Selective Sync:** *Edit Mode* vs *Render Mode* se-timeline + sinkronisasi selektif antar klip berdasarkan pilihan modul node dan cakupan klip.
- [x] **Single-File Bundler & Auto-Installer:** `build_single_file.py` & `install_resolve21.py` / `.ps1`.

---

## 5. Batasan Teknis & Rencana Rilis Berikutnya (`v1.1.0+`)

- **Syarat Lisensi Resolve:** Membutuhkan **DaVinci Resolve 21 Studio** (installer langsung dari Blackmagic Design). Versi Free dan versi Mac App Store dibatasi akses eksternal scripting & DCTL oleh Blackmagic Design / OS sandbox.
- **Target Pengembangan `v1.1.0`:**
  - Otomatisasi pembacaan langsung parameter OFX dari file ekspor `.drx` XML (*PowerGrade Reverse Parser*).
  - Showcase Macro Node Tambahan (*Animated Before/After Split Wipe* & *8-Swatch K-Means Colour Palette Strip*).
  - Polling timer ringan opsional untuk auto-refresh UI tanpa klik *Sync Active Clip* saat berpindah klip di timeline.
