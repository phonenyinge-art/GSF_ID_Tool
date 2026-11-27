# GSF ID Extractor & Play Register Helper

## Overview
Portable Windows GUI tool (`CustomTkinter` + `PyInstaller`) for extracting Google Services Framework (`android_id` / GSF ID) from Android 8–16+ devices and opening Google's Uncertified Device Registration page (`https://www.google.com/android/uncertified/`).

## Architecture & Key Files
- `adb_helper.py` — ADB resolution (`_MEIPASS/bin/adb.exe` -> `./bin/adb.exe` -> PATH -> Minimal ADB), multi-device detection, root detection (`adb_root`, `su_c`, `su_0`), and 4-tier GSF ID extraction:
  1. Non-root `content query`
  2. Root `content query`
  3. Root `gservices.db` pull (`com.google.android.gms` on Android 15/16+, `com.google.android.gsf` on Android 8–14, `find /data` fallback) with `-wal`/`-shm`/`-journal` companion files staged in `/data/local/tmp/` (fallback `/sdcard/`) and read locally via Python `sqlite3`.
- `i18n.py` — Bilingual string table (`en` / `my` Burmese) including the in-app step-by-step Guide & Troubleshooting FAQ.
- `app.py` — `CustomTkinter` GUI (`Tool` tab + `Guide` tab) with background threading and `EN / မြန်မာ` language switch.
- `bin/` — Bundled `adb.exe`, `AdbWinApi.dll`, `AdbWinUsbApi.dll`.
- `build_exe.ps1` — Verification + PyInstaller single-file `.exe` build script (`dist\GSF_ID_Tool.exe`).

## Verification & Build
```powershell
python -m py_compile app.py adb_helper.py i18n.py
python -m unittest discover -s tests -v
.\build_exe.ps1
```

## Repository
- **GitHub (Public):** `https://github.com/phonenyinge-art/GSF_ID_Tool`
- **Releases:** `dist\GSF_ID_Tool.exe` attached to GitHub Releases (`v1.0.0+`).

