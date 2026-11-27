---
name: gsf-id-tool-build
description: Verify, test, and build the standalone GSF_ID_Tool.exe Windows GUI application with bundled ADB binaries.
---

# GSF ID Tool Build & Verification

## Steps
1. Ensure ADB binaries (`adb.exe`, `AdbWinApi.dll`, `AdbWinUsbApi.dll`) exist in `d:\Anti_Projects\GSF_ID_Tool\bin\`.
2. Run syntax and unit test checks:
   ```powershell
   Set-Location d:\Anti_Projects\GSF_ID_Tool
   python -m py_compile app.py adb_helper.py i18n.py
   python -m unittest discover -s tests -v
   ```
3. Build the standalone `.exe`:
   ```powershell
   .\build_exe.ps1
   ```
4. Verify `d:\Anti_Projects\GSF_ID_Tool\dist\GSF_ID_Tool.exe` is generated and launch-test it.
