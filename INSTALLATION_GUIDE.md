# Panduan Penggunaan & Instalasi CutFlow Studio v1.2.0 (DaVinci Resolve 21 Studio)

---

## 1. Instalasi Cepat (Windows & macOS)

### Windows (PowerShell)
```powershell
powershell -ExecutionPolicy Bypass -File ".\tools\install_resolve21.ps1"
```

### Lintas OS (Windows / macOS via Python 3)
```bash
python -m pip install numpy pillow
python tools/install_resolve21.py
```

Installer `v1.2.0` otomatis menyalin:
- **Script Panel (`v1.2.0`):** `Workspace -> Scripts -> Utility -> CutFlow_Panel` dan `Scripts -> Color -> CutFlow_Panel`.
- **11 System Color Science LUTs (`v1.2.0` BT.1886):** `Support/LUT/CutFlow_System/` (`CST_IN` 7 kamera ke DWG, `CST_OUT` DWG ke Rec.709 & sRGB, serta kurva `Halation N07` & `Soft Glow N08`).
- **101 Built-in `LUT CutFlow` (13 Kategori) & 3 Shader DCTL:** `Support/LUT/CutFlow/` dan `Support/LUT/CutFlow_DCTL/`.

> **Catatan:** Jika DaVinci Resolve sedang terbuka saat instalasi dijalankan, restart Resolve satu kali atau buka **Project Settings -> Color Management -> Lookup Tables -> `Update Lists`** agar LUT baru langsung terbaca.

---

## 2. Cara Menggunakan Dual Sync: Photo Album vs Video Timeline

Di bagian atas jendela `CutFlow Studio v1.2.0`, pilih target container pada dropdown sebelah tombol **`Sync`**:
1. **`Photo Album`:**
   - Mengambil foto-foto still (`JPG / PNG / ARW / CR3 / DNG / RAF / NEF / HEIC / TIF`) di folder Media Pool aktif.
   - Membuat atau memperbarui **Photo Album** (`CutFlow Album - <NamaFolder>` menggunakan API native `PhotoAlbum` Resolve 21 bila tersedia, *Photo Album Bin*, serta *1-Frame Still Strip* agar tiap foto bernavigasi per-frame, bukan klip video 5 detik) dan otomatis memilih template output **`02 Photo Album (DWG -> sRGB 2.2)`**.
2. **`Video Timeline`:**
   - Mengambil klip media/video di folder atau seleksi aktif, membuat atau memperbarui **`CutFlow Timeline - <NamaFolder>`**, dan membuka **Color Page**.
3. **`Album + Timeline`:**
   - Membangun/memperbarui Photo Album sekaligus Video Timeline dalam satu klik.

---

## 3. Cara Menyimpan 5 Template Dasar 12-Node (`.drx`) Otomatis (Cukup 1x)

1. Buka 1 klip apa saja di **Color Page**, tekan **`Alt + S` sebanyak 11 kali** hingga terbentuk **12 Serial Node** (`01` s/d `12`).
2. Buka **Workspace -> Scripts -> Utility -> CutFlow_Panel**.
3. Pada tab **`Setup`**, klik **`Simpan .drx`** (atau langsung klik **`Terapkan 12-Node`**).
4. CutFlow otomatis menyimpan ke-5 Master Template `.drx` ke folder `~/CutFlow_Studio/Master_Templates/` (tombol berubah menjadi `Simpan .drx (5/5)`).
5. Mulai klip/foto ke-2 dan seterusnya, cukup klik **`Terapkan 12-Node`** dan seluruh 12 node langsung terbentuk otomatis tanpa menekan `Alt+S` lagi.

---

## 4. Pemetaan 12-Node Atomic (`v1.2.0`)

| Node | Fungsi | Kontrol di `CutFlow v1.2.0` |
| :--- | :--- | :--- |
| **Node 01** | `CST_IN` | Transformasi profil kamera (`Rec.709`, `S-Log3`, `V-Log`, `C-Log2`, `F-Log2`, `D-Log`, `BMD Gen5`) ke **DaVinci Wide Gamut**. |
| **Node 02** | `NR` | Sakelar `N02 NR` di tab `Tone/HSL` (otomatis bypass saat tombol `60fps: ON` aktif). |
| **Node 03** | `WB` | Slider + Input Angka `Temp (K)` (`-4000..+4000`) & `Tint` (`-100..+100`) di tab `Primary`. |
| **Node 04** | `EXPOSURE` | Slider + Input Angka `Exp (EV)` (`-4..+4`) & `Offset` di tab `Primary`. |
| **Node 05** | `CONTRAST` | Slider + Input Angka `Contrast` (netral `1.000`) & `Pivot` (`0.336` DWG) di tab `Primary`. |
| **Node 06** | `SATURATION` | Slider + Input Angka `Saturation` (netral standar DaVinci `50.00`) di tab `Primary`. |
| **Node 07** | `HALATION` | Sakelar `N07 Halation` di tab `Tone/HSL` (dilengkapi fallback kurva bahu hangat & shader DCTL). |
| **Node 08** | `GLOW` | Sakelar `N08 Glow` di tab `Tone/HSL` (dilengkapi fallback soft highlight lift). |
| **Node 09** | `8-CH HSL` | Sub-tab `N09 8-Ch HSL` (`Red` s/d `Magenta`: `Hue`, `Sat`, `Lum`, `Skin %`) + auto-ekstraksi Copy Preset. |
| **Node 10** | `TONE` | Sub-tab `N10 Tone (5)` (`Highlights`, `Shadows`, `Whites`, `Blacks`, `Vibrance`) + tombol **`Bake 4-Zona`**. |
| **Node 11** | `CST_OUT` | Konversi DWG kembali ke **`Rec.709 BT.1886 Gamma 2.4`** (Video) atau **`sRGB Gamma 2.2`** (Photo Album). |
| **Node 12** | `CREATIVE_LUT` | Tab `LUT`: katalog **101 Built-in `LUT CutFlow`**, **Top-3 Match** audisi 1-klik, & hasil **Filmic Residual `.cube`**. |
