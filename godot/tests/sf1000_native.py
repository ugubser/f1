"""Offline fixtures for the read-only Mac and Windows SDK inspection."""

import io
import plistlib
import runpy
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

TOOL = Path(__file__).resolve().parents[1] / "sf1000/tools/inspect_native.py"
inspect = runpy.run_path(str(TOOL))


class NativeInspection(unittest.TestCase):
    def test_registry_only_reports_public_model_properties(self):
        wheel = {
            "VendorID": 0x044F,
            "ProductID": 0xB692,
            "PrimaryUsagePage": 1,
            "PrimaryUsage": 4,
            "MaxOutputReportSize": 64,
            "SerialNumber": "private",
            "LocationID": 123456,
        }
        nodes = [dict(wheel, VendorID=1), dict(wheel, ProductID=1), wheel]
        expected = ["044f:b692  HID usage page 1, usage 4, max output report 64 bytes"]
        for devices in [nodes, wheel]:
            self.assertEqual(list(inspect["wheels"](plistlib.dumps(devices))), expected)
        self.assertEqual(list(inspect["wheels"](b"")), [])

    def test_windows_imports_are_not_display_exports(self):
        imports = "Import Table:\n   1 0x21 DrawImage\n"
        self.assertEqual(inspect["exports"](imports), [])
        table = "Export Table:\n Ordinal RVA Name\n  1   0x41  talk\n  2 0xaF Example\n"
        self.assertEqual(inspect["exports"](imports + table), ["talk", "Example"])

    def test_complete_labels_only(self):
        labels = ["engine_rpm", "sector_delta", "engine_rpm", "truncated.", "Tyre Wear"]
        data = "".join(f"{label:<25}: \0" for label in labels) + "ersion: \0"
        data += f"{'LED %%':<26}: \0"
        self.assertEqual(
            inspect["parameter_labels"](data.encode("utf-16le")),
            (["LED %", "Tyre Wear"], ["engine_rpm", "sector_delta"]),
        )

    def test_sdk_directory_never_runs_the_vendor_app(self):
        with tempfile.TemporaryDirectory(prefix="TM SDK ") as tmp:
            folder = Path(tmp)
            (folder / "unrelated.exe").touch()
            with self.assertRaisesRegex(ValueError, "No recognised"):
                inspect["inspect_sdk"](folder)
            app = folder / "tm_sdk_win_testapp_x64.exe"
            app.write_bytes(f"{'tyre_wear':<25}: \0".encode("utf-16le"))
            dll = folder / "tm_api_lib_x64.dll"
            dll.touch()
            output = io.StringIO()
            with patch("subprocess.run") as run, redirect_stdout(output):
                run.return_value.stdout = "Export Table:\n 1 0x01 demo\n"
                inspect["inspect_sdk"](folder)
            expected = ["/usr/bin/xcrun", "llvm-objdump", "--private-headers"]
            self.assertEqual(
                [call.args[0] for call in run.call_args_list],
                [[*expected, str(file.resolve())] for file in (dll, app)],
            )
            self.assertIn("tyre_wear", output.getvalue())
            self.assertEqual(output.getvalue().count("demo"), 2)


if __name__ == "__main__":
    unittest.main()
