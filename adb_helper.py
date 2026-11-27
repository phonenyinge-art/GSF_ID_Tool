"""ADB and GSF ID extraction backend for GSF ID Extractor & Play Register Helper."""

from __future__ import annotations

import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from typing import Callable, Optional

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
UNCERTIFIED_URL = "https://www.google.com/android/uncertified/"


@dataclass
class DeviceInfo:
    """Represents a connected Android device and its root/OS metadata."""

    serial: str
    state: str
    model: str = ""
    android_version: str = ""
    api_level: str = ""
    root_method: str = "none"  # "adb_root" | "su_c" | "su_0" | "none"

    @property
    def is_rooted(self) -> bool:
        return self.root_method != "none"

    @property
    def display_label(self) -> str:
        if self.state != "device":
            return f"{self.serial} [{self.state}]"
        name = self.model or self.serial
        ver = f"Android {self.android_version}" if self.android_version else "Android ?"
        return f"{name} ({self.serial}) — {ver}"


@dataclass
class ExtractionResult:
    """Result of a GSF ID extraction attempt."""

    success: bool
    gsf_id: str = ""
    hex_id: str = ""
    method: str = ""
    error_code: str = ""  # "no_device" | "unauthorized" | "no_root" | "not_found" | "adb_error"
    message: str = ""


def resolve_adb_path() -> Optional[str]:
    """Locate adb.exe from bundled resources, system PATH, or Minimal ADB."""
    candidates: list[str] = []

    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidates.append(os.path.join(meipass, "bin", "adb.exe"))

    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(base_dir, "bin", "adb.exe"))

    which_adb = shutil.which("adb")
    if which_adb:
        candidates.append(which_adb)

    candidates.extend([
        r"C:\Program Files (x86)\Minimal ADB and Fastboot\adb.exe",
        r"C:\Program Files\Minimal ADB and Fastboot\adb.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"),
    ])

    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def run_adb(
    args: list[str],
    serial: Optional[str] = None,
    timeout: int = 15,
    adb_path: Optional[str] = None,
) -> subprocess.CompletedProcess[str]:
    """Execute an ADB command without flashing a Windows console window."""
    exe = adb_path or resolve_adb_path()
    if not exe:
        raise FileNotFoundError("adb.exe not found")

    cmd = [exe]
    if serial:
        cmd.extend(["-s", serial])
    cmd.extend(args)

    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        creationflags=CREATE_NO_WINDOW,
    )


def _get_prop(serial: str, prop: str, adb_path: Optional[str] = None) -> str:
    res = run_adb(["shell", "getprop", prop], serial=serial, timeout=8, adb_path=adb_path)
    return res.stdout.strip() if res.returncode == 0 else ""


def detect_root_method(serial: str, adb_path: Optional[str] = None) -> str:
    """Detect whether the device has adb root, su -c, or su 0 access."""
    try:
        res = run_adb(["shell", "id"], serial=serial, timeout=8, adb_path=adb_path)
        if res.returncode == 0 and "uid=0" in res.stdout:
            return "adb_root"

        res = run_adb(["shell", "su -c id"], serial=serial, timeout=10, adb_path=adb_path)
        if res.returncode == 0 and "uid=0" in res.stdout:
            return "su_c"

        res = run_adb(["shell", "su 0 id"], serial=serial, timeout=10, adb_path=adb_path)
        if res.returncode == 0 and "uid=0" in res.stdout:
            return "su_0"
    except subprocess.TimeoutExpired:
        pass
    return "none"


def _run_root_shell(
    serial: str,
    shell_cmd: str,
    root_method: str,
    timeout: int = 15,
    adb_path: Optional[str] = None,
) -> subprocess.CompletedProcess[str]:
    """Run a shell command with the detected root escalation method."""
    if root_method == "adb_root":
        return run_adb(["shell", shell_cmd], serial=serial, timeout=timeout, adb_path=adb_path)
    if root_method == "su_0":
        escaped = shell_cmd.replace('"', '\\"')
        return run_adb(["shell", f'su 0 sh -c "{escaped}"'], serial=serial, timeout=timeout, adb_path=adb_path)
    # Default: su -c
    escaped = shell_cmd.replace("'", "'\"'\"'")
    return run_adb(["shell", f"su -c '{escaped}'"], serial=serial, timeout=timeout, adb_path=adb_path)


def list_devices(adb_path: Optional[str] = None) -> list[DeviceInfo]:
    """List connected ADB devices and enrich online devices with OS & root metadata."""
    res = run_adb(["devices", "-l"], timeout=10, adb_path=adb_path)
    devices: list[DeviceInfo] = []

    for line in res.stdout.splitlines():
        line = line.strip()
        if not line or line.startswith("List of devices"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        serial, state = parts[0], parts[1]
        info = DeviceInfo(serial=serial, state=state)
        if state == "device":
            info.model = _get_prop(serial, "ro.product.model", adb_path=adb_path)
            info.android_version = _get_prop(serial, "ro.build.version.release", adb_path=adb_path)
            info.api_level = _get_prop(serial, "ro.build.version.sdk", adb_path=adb_path)
            info.root_method = detect_root_method(serial, adb_path=adb_path)
        devices.append(info)

    return devices


def parse_content_query_id(output: str) -> Optional[str]:
    """Extract numeric android_id from `content query` output."""
    match = re.search(r"android_id\s*,\s*value=(\d+)", output)
    if match:
        return match.group(1)
    match = re.search(r"\bvalue=(\d{10,25})\b", output)
    return match.group(1) if match else None


def read_gsf_id_from_sqlite(db_path: str) -> Optional[str]:
    """Read android_id from a pulled gservices.db SQLite database."""
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        cur.execute("SELECT value FROM main WHERE name = 'android_id' LIMIT 1")
        row = cur.fetchone()
        if row and row[0] is not None:
            val = str(row[0]).strip()
            if val.isdigit():
                return val
    finally:
        conn.close()
    return None


def _get_current_user(serial: str, adb_path: Optional[str] = None) -> str:
    res = run_adb(["shell", "cmd", "activity", "get-current-user"], serial=serial, timeout=8, adb_path=adb_path)
    val = res.stdout.strip()
    return val if val.isdigit() else "0"


def _find_gservices_db_paths(
    serial: str,
    root_method: str,
    user_id: str,
    adb_path: Optional[str] = None,
) -> list[str]:
    """Return candidate gservices.db paths on the device, prioritizing Android 15/16+ gms."""
    known_paths = [
        f"/data/user/{user_id}/com.google.android.gms/databases/gservices.db",
        f"/data/user/{user_id}/com.google.android.gsf/databases/gservices.db",
        "/data/data/com.google.android.gms/databases/gservices.db",
        "/data/data/com.google.android.gsf/databases/gservices.db",
    ]
    found: list[str] = []
    for path in known_paths:
        res = _run_root_shell(serial, f'ls "{path}" 2>/dev/null', root_method, timeout=8, adb_path=adb_path)
        if res.returncode == 0 and path in res.stdout:
            found.append(path)

    if not found:
        res = _run_root_shell(
            serial,
            'find /data -iname "gservices.db" 2>/dev/null',
            root_method,
            timeout=20,
            adb_path=adb_path,
        )
        for line in res.stdout.splitlines():
            p = line.strip()
            if p.endswith("gservices.db") and p not in found:
                found.append(p)

    return found


def _pull_and_read_db(
    serial: str,
    remote_db: str,
    root_method: str,
    log_cb: Callable[[str], None],
    adb_path: Optional[str] = None,
) -> Optional[str]:
    """Copy remote gservices.db (+wal/shm/journal) to staging, pull, read, and clean up."""
    staging_bases = ["/data/local/tmp/.gsf_tmp.db", "/sdcard/.gsf_tmp.db"]
    suffixes = ["", "-wal", "-shm", "-journal"]

    for stage_base in staging_bases:
        try:
            for sfx in suffixes:
                src = f"{remote_db}{sfx}"
                dst = f"{stage_base}{sfx}"
                _run_root_shell(
                    serial,
                    f'[ -f "{src}" ] && cp "{src}" "{dst}" && chmod 644 "{dst}"',
                    root_method,
                    timeout=10,
                    adb_path=adb_path,
                )

            with tempfile.TemporaryDirectory() as tmpdir:
                local_db = os.path.join(tmpdir, "gservices.db")
                pull_res = run_adb(["pull", stage_base, local_db], serial=serial, timeout=15, adb_path=adb_path)
                if pull_res.returncode != 0 or not os.path.isfile(local_db):
                    continue

                for sfx in suffixes[1:]:
                    local_comp = os.path.join(tmpdir, f"gservices.db{sfx}")
                    run_adb(["pull", f"{stage_base}{sfx}", local_comp], serial=serial, timeout=10, adb_path=adb_path)

                val = read_gsf_id_from_sqlite(local_db)
                if val:
                    return val
        except Exception as exc:
            log_cb(f"Staging {stage_base} failed: {exc}")
        finally:
            _run_root_shell(
                serial,
                f'rm -f "{stage_base}" "{stage_base}-wal" "{stage_base}-shm" "{stage_base}-journal"',
                root_method,
                timeout=8,
                adb_path=adb_path,
            )

    return None


def extract_gsf_id(
    device: DeviceInfo,
    log_cb: Callable[[str], None] = lambda _msg: None,
    adb_path: Optional[str] = None,
) -> ExtractionResult:
    """Extract GSF ID using smart 4-tier fallback across Android 8-16+."""
    if device.state == "unauthorized":
        return ExtractionResult(
            success=False,
            error_code="unauthorized",
            message="Device is unauthorized. Allow USB Debugging on the phone screen.",
        )
    if device.state != "device":
        return ExtractionResult(
            success=False,
            error_code="no_device",
            message=f"Device is not ready (state: {device.state}).",
        )

    # Tier 1: Non-root content query
    log_cb("[1/3] Trying non-root content query...")
    res = run_adb(
        ["shell", 'content query --uri content://com.google.android.gsf.gservices/prefix --where "android_id"'],
        serial=device.serial,
        timeout=10,
        adb_path=adb_path,
    )
    gsf_id = parse_content_query_id(res.stdout)
    if gsf_id:
        return ExtractionResult(
            success=True,
            gsf_id=gsf_id,
            hex_id=hex(int(gsf_id)),
            method="non-root content query",
        )

    if not device.is_rooted:
        return ExtractionResult(
            success=False,
            error_code="no_root",
            message="Non-root query returned no ID and root access was not detected.",
        )

    # Tier 2: Root content query
    log_cb(f"[2/3] Trying root ({device.root_method}) content query...")
    res = _run_root_shell(
        device.serial,
        'content query --uri content://com.google.android.gsf.gservices/prefix --where "android_id"',
        device.root_method,
        timeout=10,
        adb_path=adb_path,
    )
    gsf_id = parse_content_query_id(res.stdout)
    if gsf_id:
        return ExtractionResult(
            success=True,
            gsf_id=gsf_id,
            hex_id=hex(int(gsf_id)),
            method=f"root ({device.root_method}) content query",
        )

    # Tier 3: Root gservices.db pull & local SQLite read
    user_id = _get_current_user(device.serial, adb_path=adb_path)
    log_cb(f"[3/3] Searching gservices.db (user {user_id})...")
    db_paths = _find_gservices_db_paths(device.serial, device.root_method, user_id, adb_path=adb_path)
    if not db_paths:
        return ExtractionResult(
            success=False,
            error_code="not_found",
            message="gservices.db not found. Open Play Store once on Wi-Fi and try again.",
        )

    for db_path in db_paths:
        log_cb(f"Pulling & reading {db_path}...")
        gsf_id = _pull_and_read_db(device.serial, db_path, device.root_method, log_cb, adb_path=adb_path)
        if gsf_id:
            return ExtractionResult(
                success=True,
                gsf_id=gsf_id,
                hex_id=hex(int(gsf_id)),
                method=f"sqlite ({db_path})",
            )

    return ExtractionResult(
        success=False,
        error_code="not_found",
        message="gservices.db was found, but android_id is missing. Open Play Store on Wi-Fi first.",
    )


def clear_play_cache(device: DeviceInfo, adb_path: Optional[str] = None) -> tuple[bool, str]:
    """Clear Play Store data/cache and Play Services cache (if rooted)."""
    res = run_adb(["shell", "pm", "clear", "com.android.vending"], serial=device.serial, timeout=15, adb_path=adb_path)
    if device.is_rooted:
        _run_root_shell(
            device.serial,
            "rm -rf /data/data/com.google.android.gms/cache/*",
            device.root_method,
            timeout=10,
            adb_path=adb_path,
        )
    ok = res.returncode == 0 and "Success" in res.stdout
    return ok, (res.stdout.strip() or res.stderr.strip())


def reboot_device(device: DeviceInfo, adb_path: Optional[str] = None) -> tuple[bool, str]:
    """Reboot the selected Android device."""
    res = run_adb(["reboot"], serial=device.serial, timeout=10, adb_path=adb_path)
    return res.returncode == 0, (res.stdout.strip() or res.stderr.strip())
