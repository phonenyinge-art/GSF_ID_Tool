# GSF ID Extractor & Play Register Helper

A portable Windows GUI tool (**English / မြန်မာ** bilingual) to extract the **Google Services Framework (GSF) Android ID** across **Android 8–16+** devices and help register uncertified devices with Google Play.

## Features
- **Zero-Setup Portable `.exe`**: Bundles `adb.exe` and required DLLs (`AdbWinApi.dll`, `AdbWinUsbApi.dll`) — no separate ADB or Python installation required.
- **Smart 4-Tier Extraction (Android 8–16+)**:
  1. Non-root `content query`
  2. Root `content query` (`adb root` / `su -c` / `su 0`)
  3. Root `gservices.db` pull — checks both **Android 15/16+** (`com.google.android.gms/databases/gservices.db`) and **Android 8–14** (`com.google.android.gsf/databases/gservices.db`), plus `find /data` fallback
  4. Reads SQLite locally with Python `sqlite3` (including `-wal`, `-shm`, and `-journal` companion files) — works even when the phone has no `sqlite3` binary
- **Bilingual UI & In-App Guide (`EN / မြန်မာ`)**: Switchable interface with a built-in step-by-step guide and troubleshooting FAQ.
- **Post-Register Helpers**: One-click Copy ID, Open Google Uncertified Registration Page (`https://www.google.com/android/uncertified/`), Clear Play Store Cache, and Reboot Device.

## Download
Download the ready-to-use **`GSF_ID_Tool.exe`** from the **[Releases](../../releases/latest)** page.

## Build from Source
```powershell
python -m pip install customtkinter pyinstaller
.\build_exe.ps1
```
