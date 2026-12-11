# CutFlow Studio - Engineering & Build Log

Catatan teknis proses perancangan, audit aset, verifikasi mesin warna, bundling, serta hasil eksekusi instalasi ke sistem **DaVinci Resolve 21 Studio**.

---

## Build Entry `#007` - `CutFlow Studio v1.4.0` (2026-12-11 +07:00)

### 1. Plan B Architecture, 4 Multi-Level PowerGrades, English Teal `#00dbc2` UI, 244 LUTs & `SKILL.md`
1. **Root-Cause Audit of Resolve `21.0.4.0005` (`Project.db`, `qwindows.dll` & `davinci_resolve.log`):**
   - Confirmed `Sm2MpPhotoAlbumClip` owns an internal `Sm2Sequence` with zero row in `Sm2Timeline`, causing `project.GetCurrentTimeline()` to return `None` or a background `Sm2Timeline` even when a manually created Photo Album is open on screen.
   - Confirmed Qt 5.15 `platforms\qwindows.dll` has zero implementation of `UIA_AutomationIdPropertyId` (`30011`), while supporting `UIA_NamePropertyId` (`30005`), `UIA_ControlTypePropertyId` (`30003`), bounding rectangles, and `InvokePattern` (`10000`).
2. **Plan B Implementation (`photo_album_driver.py` & `resolve_bridge.py`):**
   - Removed Header Row 2 (`CmbSyncTarget`, `EdtAlbumName`, `BtnSyncMedia`).
   - Implemented `detect_active_sequence_from_resolve_log()` (`Current sequence (<Name>) is changed`) + `PhotoAlbumVirtualClipProxy` + full-state `.drx` baking (`corrector_type=1` Primary CDL + `0x860000A0/A1` 3D `.cube` LUTs + companion `96x54` `.png` thumbnail) applied via `Project.GetGallery()` (`CutFlow Live`) and Color Page Gallery `Apply Grade`.
3. **4 Multi-Level PowerGrade `.drx` Templates (`drx_builder.py` & `constants.py`):**
   - Added `Simple Grade (8 Nodes)`, `Standard Grade (12 Nodes)`, `Masking Grade (14 Nodes)` (with Compound `MASKING` Node `F7.8 = 126`), and `Effect PowerGrade (20 Nodes)` (matching FigJam `Power Grade CutFlow` with Compound `MASKING` + Dual Parallel Mixers `F7.8 = 68`).
4. **English Teal `#00dbc2` UI, 36-Category / 244-LUT Catalog & `SKILL.md`:**
   - Translated 100% of plugin UI to English, applied `#00dbc2` Teal accent (`10.5:1` AAA contrast), removed `"CopyCat"` text, expanded `LblAlertBanner` to `44px` min-height, synced all **36 folders / 244 `Lancea_*.cube` LUTs**, and authored `.agents/skills/cutflow-davinci-resolve/SKILL.md` + `SKILL.md`.

---

## Build Entry `#006` - `CutFlow Studio v1.3.2` (2026-12-10 +07:00)

### 1. Perbaikan Kritis Force Close & Dukungan Penuh Thumbnail View pada `Add Photo Album`
1. **Analisis Forensik Video Demo (`Video_Project_2.mp4`), `Resolve.exe`, & `davinci_resolve.log`:**
   - Mengidentifikasi bahwa mode default Media Pool (**Thumbnail View**) di DaVinci Resolve `21.0.4.0005` memakai widget `mediaPoolClipThumbViewWidget` di dalam `UiQMediaPoolClipViewContainer` (`frameClipViewContainer`), sedangkan `mediaPoolClipView` (List View) dalam keadaan tersembunyi (`is_offscreen=True`).
   - Menghapus `_NudgeCutFlowGuard` yang menggeser jendela ke `x = -3200` (penyebab jendela plugin menghilang dari layar) serta menghapus seluruh pengiriman `VK_ESCAPE` (penyebab `QDialog::reject()` menutup paksa jendela `UIManager` CutFlow).
2. **Implementasi Flow Manual Add Photo Album + Aktivasi Grading Otomatis:**
   - Menambahkan deteksi multi-view (`mediaPoolClipThumbViewWidget`, `mediaPoolClipView`, `mediaPoolClipThumbViewFrame`, `frameClipViewContainer`), seleksi foto otomatis (`mp.SetSelectedClip` + `Ctrl+A` / `Shift+Arrow` terverifikasi via `mp.GetSelectedClips()`), eksekusi `Create New Photo Album Using Selected Clips...` -> `UiPhotoNewPhotoAlbumDlg` -> `Create`, serta pembukaan `Open Album` otomatis dan fallback `GetItemListInTrack("video", 1)[0]` agar foto di dalam Photo Album langsung aktif untuk grading (baik lewat `+ Photo Album` maupun tombol `Muat`).

---

## Build Entry `#005` - `CutFlow Studio v1.3.1` (2026-12-10 +07:00)

### 1. Perbaikan Pemisahan Asli `Photo Album` vs `Timeline` di DaVinci Resolve 21
1. **Audit Database & Binary DaVinci Resolve `21.0.4.0005`:**
   - Mengonfirmasi bahwa item **Photo Album** asli di Media Pool DaVinci Resolve 21 disimpan sebagai `Sm2MpPhotoAlbumClip` (ikon tumpukan foto, memiliki `Sm2Sequence` internal tanpa baris di tabel `Sm2Timeline`), sedangkan **Timeline** disimpan sebagai `Sm2MpTimelineClip` + `Sm2Timeline` (ikon strip timeline `[===]`).
   - Karena `SmMediaPoolScriptProxy` pada DaVinci Resolve `21.0.4.0005` belum mengekspos `CreatePhotoAlbumFromClips`, fallback ke `CreateEmptyTimeline` / `CreateTimelineFromClips` di `v1.3.0` membuat objek Timeline biasa ketika pengguna memilih Photo Album.
2. **Native DaVinci Resolve Photo Album Driver (`src/core/photo_album_driver.py`) & Pemisahan Mode:**
   - Menghapus total fallback pembuatan Timeline dari `ResolveBridge.create_photo_album_from_imported()` sehingga mode **`Photo Album`** tidak pernah lagi membuat Timeline atau subfolder (`AddSubFolder`).
   - Membangun `photo_album_driver.py` berbasis 64-bit Windows `ctypes` `IUIAutomation` (Per-Monitor DPI Aware) + AppleScript macOS yang mengeksekusi alur native DaVinci Resolve pada `mediaPoolClipView`: `Create New Photo Album Using Selected Clips...` -> `UiPhotoNewPhotoAlbumDlg` (`lineEditName` + `btnCreate`), serta mendukung penambahan foto ke Photo Album yang sudah ada melalui `Add Photo(s) to Album` -> `<NamaAlbum>` (dengan prioritas API native `CreatePhotoAlbumFromClips` apabila tersedia di Resolve `21.1.2+`).
   - Menambahkan deteksi kontainer `is_photo_album_mp_item()` dan `_get_all_sm2timeline_names()` di `resolve_bridge.py` agar daftar Photo Album dan Timeline tidak pernah bercampur, serta menyempurnakan pemilih eksplisit **`Photo Album`** (`+ Photo Album` / `+ Tambah Foto`) vs **`Timeline`** (`+ Timeline`) di header `panel_app.py`.

---

## Build Entry `#004` - `CutFlow Studio v1.3.0` (2026-12-09 +07:00)

- **Native `.drx` Generator (`src/color_engine/drx_builder.py`):** Menyematkan **ResolveFX Color Space Transform v2** asli (`com.blackmagicdesign.resolvefx.colorspacetransformv2`) pada Node 01 (`CST IN`) dan Node 11 (`CST OUT`), serta **12 Node Label (`F6`)** lengkap pada seluruh 5 Master `.drx`.
- **Standarisasi 101 Built-in LUT (`CutFlow_xxxxxx.cube`):** Merename seluruh 101 file `.cube` di `LUT CutFlow/` beserta header `TITLE "CutFlow_..."` dan pembersihan lawas otomatis di installer.
- **Penyederhanaan UI Pemula & CopyCat Copy Preset:** Tab disederhanakan menjadi `Setup`, `Dasar`, `Warna`, `LUT`, `Batch`; Tab 4 (`LUT`) disederhanakan menjadi 3 langkah jelas; ditambah fitur `Before / After`, `Restore`, dan ekstraksi Copy Preset bergaya CopyCat (Lab chroma-weighted + multi-anchor PCHIP).

---

## Build Entry `#003` - `CutFlow Studio v1.2.0` (2026-12-09 00:47 +07:00)

### 1. Perbaikan Arsitektur & Fitur Berdasarkan Evaluasi Penggunaan `v1.1.0`
1. **Dual Sync Engine (`Photo Album` vs `Video Timeline` vs `Album + Timeline`):**
   - Menambahkan pemilih target sinkronisasi eksplisit (`CmbSyncTarget`) di header panel.
   - `ResolveBridge.sync_media_target()` melakukan *introspection* dinamis terhadap API native `PhotoAlbum` DaVinci Resolve 21 (`CreatePhotoAlbumFromClips`, `CreatePhotoAlbum`, `AddPhotos`, `GetCurrentPhotoAlbum`), membuat *Photo Album Bin* di Media Pool, serta membangun *1-Frame-Per-Photo Still Strip* (`startFrame=0, endFrame=0`) agar navigasi foto berlangsung per-frame dan kompatibel lintas versi Resolve 21.0 maupun 21.1+.
2. **DWG Pipeline-Aware Copy Preset Solver (`v1.2.0`):**
   - Memperbaiki `export_clean_source_still()` agar membypass seluruh node grading (`N02..N10` & `N12`) dan hanya mempertahankan `N01 CST_IN` + `N11 CST_OUT`.
   - Membangun `simulate_dwg_pipeline_np()` di `copy_param_solver.py` yang mensimulasikan Node `01..11` secara eksak di ruang DWG/DI sehingga Node 10 (`Tone`) dan Node 12 (`Residual .cube`) tidak pernah menggandakan kurva tonal.
   - Memperbaiki kurva `Rec.709 Gamma 2.4` menjadi **ITU-R BT.1886 murni** dan matriks invers `_MAT_DWG_TO_REC709` (galat roundtrip CST netral terukur `1.95e-8`, turun dari `0.0248`).
   - Mengganti matriks kovarians MKL 2x2 dengan kurva monotonik PCHIP 5-titik + *3-zone split-toning* + *Bayesian-shrunk 8-sector hue warper* + *3D lattice smoothing*, serta menambahkan kompensasi LUT otomatis pada mode *Auto-Match 101 LUT*.
3. **Compact Darkroom Console UI (Standar AntiSlop & `DESIGN.md`):**
   - Merancang ulang `panel_app.py` menjadi konsol ringkas **`395 x 435 px`** (minimum **`360 x 405 px`**) dengan 5 tab fokus (`Setup`, `Primary`, `Tone/HSL`, `LUT`, `Batch`).
   - Memverifikasi seluruh pasangan warna menggunakan `contrast-check.py` (rasio kontras teks `6.71:1` s/d `16.29:1` WCAG AA/AAA, kontras batas kontrol `3.44:1` >= `3.0:1`).
   - Menjalankan pengujian *click-through* terotomasi pada **121 widget ber-ID** (seluruh tab, tombol Sync 3 mode, toggle 60fps, Copy Preset 3 mode, Top-3 Match, 16 pasang Slider/LineEdit/Reset, Batch Sync, dan Preset JSON lulus 100%).

### 2. Hasil Eksekusi Bundler & Installer `v1.2.0` (`SUCCESS` - Zero Warnings)
- **Bundle Output:** `dist/CutFlow_Panel.py` (**6 Modul, 243.230 bytes**, lulus validasi Python AST).
- **Terpasang di DaVinci Resolve 21 Studio:**
  - Script Panel: `Fusion/Scripts/Utility/CutFlow_Panel.py` & `Fusion/Scripts/Color/CutFlow_Panel.py`
  - System CST/FX LUTs (`v1.2.0` BT.1886): **11/11** diregenerasi di `Support/LUT/CutFlow_System/`
  - Custom DWG DCTLs: **3/3** di `Support/LUT/CutFlow_DCTL/`
  - Built-in LUT CutFlow: **101/101** (13 kategori) di `Support/LUT/CutFlow/`

---

## Build Entry `#002` - `CutFlow Studio v1.1.0` (2026-12-08 23:41 +07:00)

- Penambahan QSS awal, 11 pre-baked System LUTs (`src/color_engine/system_luts.py`), konektor live Node 09 (`8-Ch HSL`) & Node 10 (`Tone`), serta generator otomatis 5 file Master `.drx` (`194.253 bytes`).

---

## Build Entry `#001` - `CutFlow Studio v1.0.0` (2026-12-08 19:50 +07:00)

- Rilis perdana 5 modul (`100.983 bytes`), audit 101 file `.cube` di `LUT CutFlow/` (mendukung multi-grid `16^3` s/d `64^3` dan domain negatif `rfckid_insta2.cube`), serta instalasi awal ke DaVinci Resolve 21 Studio.
