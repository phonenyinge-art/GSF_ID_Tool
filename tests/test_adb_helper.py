"""Unit tests for adb_helper.py."""

import os
import sqlite3
import tempfile
import unittest
from subprocess import CompletedProcess
from unittest.mock import patch

from adb_helper import (
    DeviceInfo,
    extract_gsf_id,
    list_devices,
    parse_content_query_id,
    read_gsf_id_from_sqlite,
)


class TestAdbHelper(unittest.TestCase):
    def test_parse_content_query_id(self) -> None:
        sample = "Row: 0 name=android_id, value=4429934239778781256\n"
        self.assertEqual(parse_content_query_id(sample), "4429934239778781256")
        self.assertIsNone(parse_content_query_id("No result found."))

    def test_read_gsf_id_from_sqlite(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "gservices.db")
            conn = sqlite3.connect(db_path)
            conn.execute("CREATE TABLE main (name TEXT PRIMARY KEY, value TEXT)")
            conn.execute("INSERT INTO main (name, value) VALUES ('android_id', '4429934239778781256')")
            conn.commit()
            conn.close()

            self.assertEqual(read_gsf_id_from_sqlite(db_path), "4429934239778781256")

    @patch("adb_helper.run_adb")
    def test_list_devices_parses_online_and_unauthorized(self, mock_run_adb) -> None:
        def side_effect(args, serial=None, timeout=15, adb_path=None):
            if args == ["devices", "-l"]:
                return CompletedProcess(
                    args, 0,
                    "List of devices attached\nABC123 device model:CPH2631\nXYZ789 unauthorized\n",
                    "",
                )
            if args == ["shell", "getprop", "ro.product.model"]:
                return CompletedProcess(args, 0, "CPH2631\n", "")
            if args == ["shell", "getprop", "ro.build.version.release"]:
                return CompletedProcess(args, 0, "16\n", "")
            if args == ["shell", "getprop", "ro.build.version.sdk"]:
                return CompletedProcess(args, 0, "36\n", "")
            if args == ["shell", "id"]:
                return CompletedProcess(args, 0, "uid=2000(shell)\n", "")
            if args == ["shell", "su -c id"]:
                return CompletedProcess(args, 0, "uid=0(root)\n", "")
            return CompletedProcess(args, 1, "", "")

        mock_run_adb.side_effect = side_effect
        devs = list_devices(adb_path="adb.exe")
        self.assertEqual(len(devs), 2)
        self.assertEqual(devs[0].model, "CPH2631")
        self.assertEqual(devs[0].android_version, "16")
        self.assertEqual(devs[0].root_method, "su_c")
        self.assertEqual(devs[1].state, "unauthorized")
        self.assertFalse(devs[1].is_rooted)

    @patch("adb_helper.run_adb")
    def test_extract_gsf_id_non_root_success(self, mock_run_adb) -> None:
        mock_run_adb.return_value = CompletedProcess(
            ["adb"], 0, "Row: 0 name=android_id, value=1234567890123456789\n", ""
        )
        dev = DeviceInfo(serial="ABC123", state="device", model="Test", android_version="13", api_level="33")
        res = extract_gsf_id(dev, adb_path="adb.exe")
        self.assertTrue(res.success)
        self.assertEqual(res.gsf_id, "1234567890123456789")
        self.assertEqual(res.method, "non-root content query")

    def test_extract_gsf_id_unauthorized(self) -> None:
        dev = DeviceInfo(serial="XYZ789", state="unauthorized")
        res = extract_gsf_id(dev, adb_path="adb.exe")
        self.assertFalse(res.success)
        self.assertEqual(res.error_code, "unauthorized")


if __name__ == "__main__":
    unittest.main()
