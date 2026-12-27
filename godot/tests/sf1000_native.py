"""Offline verification of the display encoders and read-only inspection tools."""

import io
import plistlib
import runpy
import struct
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

TOOL = Path(__file__).resolve().parents[1] / "sf1000/tools/inspect_native.py"
inspect = runpy.run_path(str(TOOL))


class NativeEncoder(unittest.TestCase):
    def test_portable_c99(self):
        source = TOOL.parents[1] / "native/telemetry.c"
        tests = Path(__file__).resolve().with_name("sf1000_telemetry.c")
        with tempfile.TemporaryDirectory(prefix="SF1000 test ") as tmp:
            binary = Path(tmp) / "verify"
            subprocess.run(
                [
                    "cc",
                    "-std=c99",
                    "-Wall",
                    "-Wextra",
                    "-Wconversion",
                    "-pedantic",
                    "-Werror",
                    str(source),
                    str(tests),
                    "-o",
                    str(binary),
                ],
                check=True,
                timeout=60,
            )
            subprocess.run([str(binary)], check=True, timeout=10)


class NativeInspection(unittest.TestCase):
    # Only the first display message is from a published T248 recording.
    # The compact format comes from the SDK formatter with a test profile.
    classic = bytes.fromhex("d0631800ea5054072b1e540821035409ff04460bf2050400")
    compact = bytes.fromhex(
        "d06320007f1c13040060170085030701191d0f02060be004030709cdccff4200"
    )

    @staticmethod
    def report(message, prefix=b""):
        return (b"\x60\x00" + prefix + bytes([0x42, len(message)]) + message).ljust(
            64, b"\0"
        )

    def test_display_envelopes(self):
        classify = inspect["classify_report"]
        self.assertEqual(classify(self.report(self.classic)), "classic fields")
        self.assertEqual(classify(self.report(self.compact)), "compact group")
        self.assertEqual(classify(self.report(bytes.fromhex("d0630600e6b8"))), "idle")
        self.assertEqual(
            classify(self.report(bytes.fromhex("d0630900f6ef130400"))),
            "compact count only",
        )
        mixed = self.report(self.classic, b"test")
        self.assertEqual(classify(mixed), "display with other bytes")
        self.assertEqual(
            classify(self.report(self.classic)[:-1] + b"x"), "display with other bytes"
        )

    def test_size_checksum_and_unrecognised_reports(self):
        classify = inspect["classify_report"]
        report = self.report(self.classic)
        self.assertEqual(classify(report[:-1]), "wrong size")
        self.assertEqual(classify(bytes(64)), "other report")
        self.assertEqual(classify(b"\x0a" + report[1:]), "other report")
        for index in (3, 6, 7, 8, 11, 27):
            damaged = bytearray(report)
            damaged[index] ^= 1
            error = "bad display length" if index < 8 else "bad display checksum"
            self.assertEqual(classify(damaged), error)
        self.assertEqual(
            classify(self.report(self.classic, bytes(37))[:64]), "bad display length"
        )

    def test_export_only_prints_counts(self):
        report = self.report(self.classic)
        lines = [
            report.hex().encode(),
            report.hex(":").encode(),
            b"",
            b"private",
            b"\xff",
        ]
        output = io.StringIO()
        with patch("subprocess.run") as run, redirect_stdout(output):
            inspect["inspect_reports"](lines)
            run.assert_not_called()
        self.assertEqual(
            output.getvalue(), "     2  classic fields\n     2  invalid hex\n"
        )
        with self.assertRaisesRegex(ValueError, "No exported reports"):
            inspect["inspect_reports"]([])

    pcap_header = struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 4160, 220)

    @staticmethod
    def pcap_record(report, event=b"S", transfer=1, endpoint=2, flag=b"="):
        # QEMU's usbmon header includes its own size in the captured length.
        size = len(report) + 64
        usb = bytearray(64)
        struct.pack_into("<cBB", usb, 8, event, transfer, endpoint)
        usb[15:16] = flag
        struct.pack_into("<II", usb, 32, len(report), size)
        return struct.pack("<IIII", 0, 0, size, size) + usb + report

    def test_qemu_capture_counts_only_interrupt_out_submissions(self):
        classic = self.report(self.classic)
        ignored = self.pcap_header + b"".join(
            [
                self.pcap_record(classic, endpoint=0x81),
                self.pcap_record(classic, event=b"C"),
                self.pcap_record(classic, transfer=2, endpoint=0),
                self.pcap_record(classic, transfer=3),
                self.pcap_record(classic, flag=b">"),
                self.pcap_record(classic[:-1]),
            ]
        )
        with self.assertRaisesRegex(ValueError, "No 64-byte interrupt OUT"):
            inspect["inspect_reports"](io.BytesIO(ignored), qemu=True)
        data = ignored + self.pcap_record(classic)
        data += self.pcap_record(self.report(self.compact))
        output = io.StringIO()
        with patch("subprocess.run") as run, redirect_stdout(output):
            inspect["inspect_reports"](io.BytesIO(data), qemu=True)
            run.assert_not_called()
        self.assertEqual(
            output.getvalue(), "     1  classic fields\n     1  compact group\n"
        )

    def test_qemu_corruption_rejected_without_partial_results(self):
        record = self.pcap_record(self.report(self.classic))
        valid = self.pcap_header + record
        for malformed in [
            valid[:18],
            valid[:20] + struct.pack("<I", 1) + record,
            valid[:16] + struct.pack("<I", 0xFFFFFFFF) + valid[20:],
            valid + record[:10],
            valid + record[:-1],
            valid + struct.pack("<IIII", 0, 0, 0xFFFFFFFF, 0xFFFFFFFF),
            valid + record[:52] + struct.pack("<I", 127) + record[56:],
        ]:
            with (
                self.subTest(size=len(malformed)),
                redirect_stdout(io.StringIO()) as out,
            ):
                with self.assertRaises(ValueError):
                    inspect["inspect_reports"](io.BytesIO(malformed), qemu=True)
                self.assertEqual(out.getvalue(), "")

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
