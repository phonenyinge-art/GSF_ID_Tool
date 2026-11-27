$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectDir

# Ensure bundled ADB binaries exist
$BinDir = Join-Path $ProjectDir "bin"
if (-not (Test-Path (Join-Path $BinDir "adb.exe"))) {
    $MinimalAdb = "C:\Program Files (x86)\Minimal ADB and Fastboot"
    if (Test-Path (Join-Path $MinimalAdb "adb.exe")) {
        New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
        Copy-Item "$MinimalAdb\adb.exe","$MinimalAdb\AdbWinApi.dll","$MinimalAdb\AdbWinUsbApi.dll" -Destination $BinDir -Force
    } else {
        throw "adb.exe not found in bin/ or Minimal ADB and Fastboot."
    }
}

python -m py_compile app.py adb_helper.py i18n.py
python -m unittest discover -s tests -v

python -m PyInstaller `
    --noconfirm `
    --onefile `
    --windowed `
    --name "GSF_ID_Tool" `
    --add-data "bin;bin" `
    --collect-all customtkinter `
    app.py

Write-Host "`nBuild complete: $(Join-Path $ProjectDir 'dist\GSF_ID_Tool.exe')" -ForegroundColor Green
