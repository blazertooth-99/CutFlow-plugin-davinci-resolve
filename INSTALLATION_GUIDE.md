# Panduan Penggunaan & Instalasi CutFlow Studio v1.3.2 (DaVinci Resolve 21 Studio)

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

Installer `v1.3.2` otomatis menyiapkan:
- **Script Panel (`v1.3.2`):** `Workspace -> Scripts -> Utility -> CutFlow_Panel` dan `Scripts -> Color -> CutFlow_Panel`.
- **3 Master `.drx` Berlabel + Native ResolveFX CST:** `~/CutFlow_Studio/Master_Templates/` (serta generator `.drx` dinamis untuk 10 profil kamera).
- **101 Koleksi `CutFlow_xxxxxx.cube` (13 Kategori):** `Support/LUT/CutFlow/` (otomatis membersihkan nama file LUT versi lama agar tidak duplikat).
- **System LUTs & 3 Shader DCTL:** `Support/LUT/CutFlow_System/` dan `Support/LUT/CutFlow_DCTL/`.

> **Tips:** Bila DaVinci Resolve sedang menyala saat instalasi dijalankan, buka **Project Settings -> Color Management -> Lookup Tables -> `Update Lists`** (atau restart Resolve 1x) agar daftar LUT `CutFlow_xxxxxx` langsung terbaca.

---

## 2. Memilih Tambah `Photo Album` Asli vs `Timeline` (Sesuai DaVinci Resolve)

1. **Import** foto atau klip ke **Media Pool**, lalu **Select (pilih)** item yang diinginkan di Media Pool.
2. Pada bar atas `CutFlow Studio`, pilih jenis container yang ingin dibuat:
   - **`Photo Album`:** Ketik nama album lalu klik **`+ Photo Album`** untuk membuat objek **Photo Album asli DaVinci Resolve (`Sm2MpPhotoAlbumClip` berikon tumpukan foto, bukan Timeline)**. Jika nama Photo Album sudah ada, tombol otomatis menjadi **`+ Tambah Foto`** (`Add Photo(s) to Album`).
   - **`Timeline`:** Ketik nama timeline lalu klik **`+ Timeline`** untuk membuat **Timeline** standar DaVinci Resolve (`Create New Timeline Using Selected Clips`).

---

## 3. Memasang 12-Node + CST Berlabel (1 Klik, Tanpa `Alt+S`)

Di `CutFlow v1.3.0`, Anda **tidak perlu lagi** menekan `Alt + S` 11 kali secara manual:
1. Pada Tab **`Setup`**, pilih profil **`Kamera`** (misal `Foto Kamera / HP (sRGB)`, `Standar / Non-LOG (Rec.709)`, `Sony (S-Log3 / S-Gamut3.Cine)`, dll.) dan **`Output`** (`Video Standar (Rec.709)`, `Photo Album (Foto sRGB)`, atau `Film Analog`).
2. Klik **`Pasang 12-Node + CST Berlabel`**.
3. Seluruh 12 node langsung terbentuk rapi di *Node Graph* lengkap dengan **Node Label** di setiap node serta efek asli **ResolveFX `Color Space Transform`** pada **Node 01 (`CST IN`)** dan **Node 11 (`CST OUT`)**.

---

## 4. Pemetaan Label & Fungsi 12-Node (`v1.3.0`)

| Node | Label di Node Graph | Fungsi & Kontrol di `CutFlow v1.3.0` |
| :--- | :--- | :--- |
| **Node 01** | `CST IN` | Efek asli **ResolveFX Color Space Transform**: Kamera -> **DaVinci Wide Gamut / Intermediate**. |
| **Node 02** | `DENOISE (NR)` | Efek **Spatial Noise Reduction** (centang `Denoise` di Tab `Warna`). |
| **Node 03** | `WHITE BALANCE` | Slider `Temp (Suhu)` & `Tint (Corak)` di Tab `Dasar`. |
| **Node 04** | `EXPOSURE` | Slider `Exposure` & `Hitam (Matte)` di Tab `Dasar`. |
| **Node 05** | `CONTRAST` | Slider `Contrast` (berpusat di Pivot `0.336` DWG) di Tab `Dasar`. |
| **Node 06** | `SATURATION` | Slider `Saturation` (`50.00` = Netral standar DaVinci) di Tab `Dasar`. |
| **Node 07** | `HALATION` | Efek asli **ResolveFX Halation** (centang `Halation` di Tab `Warna`). |
| **Node 08** | `GLOW` | Efek asli **ResolveFX Glow** (centang `Glow` di Tab `Warna`). |
| **Node 09** | `HSL COLOR` | Sub-tab `8 Warna (HSL)` di Tab `Warna` (otomatis langsung teraplikasi saat digeser). |
| **Node 10** | `TONE` | Sub-tab `Tone Cahaya` (`Highlights`, `Shadows`, `Whites`, `Blacks`, `Vibrance`). |
| **Node 11** | `CST OUT` | Efek asli **ResolveFX Color Space Transform**: DWG -> **`Rec.709 2.4`** atau **`Foto sRGB`**. |
| **Node 12** | `CREATIVE LUT` | Tab `LUT`: koleksi **101 `CutFlow_xxxxxx.cube`**, rekomendasi Copy Preset, & simpan LUT baru. |
