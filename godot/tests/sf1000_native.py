"""Offline verification of the display encoders and read-only inspection tools."""

import csv
import io
import os
import plistlib
import runpy
import struct
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

TOOL = Path(__file__).resolve().parents[1] / "sf1000/tools/inspect_native.py"
inspect = runpy.run_path(str(TOOL))


REFERENCE = TOOL.parents[1] / "reference"


class WindowsEvidence(unittest.TestCase):
    def test_isolated_effects(self):
        phases = {}
        last = -1
        with (REFERENCE / "force.csv").open(newline="", encoding="ascii") as stream:
            for row in csv.DictReader(stream):
                timestamp = int(row["relative_us"])
                self.assertGreater(timestamp, last)
                last = timestamp
                decoded = inspect["isolated_effect"](bytes.fromhex(row["report_hex"]))
                self.assertIsNotNone(decoded)
                phases.setdefault(row["phase"], []).append(decoded)
        self.assertEqual(list(phases), ["startup", "spring", "damper", "sine", "exit"])
        self.assertEqual([len(events) for events in phases.values()], [5, 103, 106, 47, 2])
        session = ("session", (5,))
        self.assertEqual(phases["startup"], [("session", (4,))] + [session] * 4)
        self.assertEqual(phases["exit"], [session, ("session", (0,))])
        for name in ("spring", "damper", "sine"):
            self.assertEqual(phases[name][0], session)
            self.assertEqual(phases[name][-3:], [("stop", ()), ("stop", ()), session])
        for name, updates, starts, peak in (("spring", 28, 70, (12974, 2182)),
                                             ("damper", 29, 72, (654, 655))):
            create, *ramp = phases[name][1:-3]
            self.assertEqual(create[0], name)
            self.assertEqual(create[1][-1], 90)
            self.assertEqual([kind for kind, _ in ramp],
                             ["condition update"] * updates + ["start"] * starts)
            previous = create[1][0]
            for _, (left, right, a, b) in ramp[:updates]:
                self.assertEqual((left, a), (right, b))
                self.assertGreater(left, previous)
                previous = left
            self.assertEqual((left, a), peak)
        sine = phases["sine"][1:-3]
        self.assertEqual(sine[0], ("sine", (108, 70, 70)))
        self.assertEqual(sine.count(("start", ())), 21)
        self.assertEqual(sine.count(("stop", ())), 14)
        commands = [333, 416, 500, 566, 650, 733, 800]
        self.assertEqual([values[0] for kind, values in sine if kind == "magnitude update"],
                         [command * 32767 // 10000 for command in commands])

    def test_unrelated_reports_are_not_motor_evidence(self):
        for data in ("600042", "60000189010001", "6000028901", "600001eb", "6000018e73"):
            self.assertIsNone(inspect["isolated_effect"](bytes.fromhex(data).ljust(64, b"\0")))
        self.assertIsNone(inspect["isolated_effect"](b"\x60\x00\x01\x89\x01"))

    def test_both_testers_cover_the_classic_catalogue(self):
        with (REFERENCE / "classic.csv").open(newline="", encoding="ascii") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([int(row["id"]) for row in rows], list(range(5, 83)))
        self.assertEqual(len({row["tester_label"] for row in rows if row["tester_label"]}), 77)
        self.assertEqual(rows[0]["mapping"], "unknown")
        for version, count in (("1.39", 2363), ("2.71", 3246)):
            samples = (REFERENCE / f"sdk-{version}.hex").read_text().splitlines()
            self.assertEqual(sum(int(row["count_" + version]) for row in rows), count)
            seen = set()
            for sample in samples:
                message = bytes.fromhex(sample)
                for key, tag, value in inspect["classic_fields"](message):
                    self.assertIn(key, range(5, 83))
                    row = rows[key - 5]
                    self.assertEqual(tag, int(row["tag_hex"], 16))
                    self.assertIn(str(len(value)), row["payload_bytes"].split("/"))
                    self.assertGreater(int(row["count_" + version]), 0)
                    if key == 35:
                        self.assertEqual(value, b"C2")
                    if key == 68:
                        self.assertEqual(value, b"F1 2k023" if version == "1.39" else b"MyGameTitle")
                    seen.add(key)
            self.assertEqual(seen, set(range(5, 83)))

    def test_malformed_classic_fields(self):
        for body in ("43", "5401ff", "460100", "5006", "400800000000000100",
                     "400a0001000100010000", "5008000000010000", "13"):
            message = bytearray.fromhex("d06300000000" + body)
            struct.pack_into("<H", message, 2, len(message))
            struct.pack_into("<H", message, 4, inspect["display_checksum"](message))
            with self.subTest(body=body), self.assertRaises(ValueError):
                inspect["classic_fields"](message)
        valid = bytearray.fromhex((REFERENCE / "sdk-1.39.hex").read_text().splitlines()[0])
        valid[-1] ^= 1
        with self.assertRaises(ValueError):
            inspect["classic_fields"](valid)

    def test_v2_labels_retain_truncation(self):
        labels = (REFERENCE / "v2.txt").read_text().splitlines()
        self.assertEqual(len(set(labels)), 125)
        self.assertEqual(sum(v.endswith(".") for v in labels), 18)
        data = "".join(f"{v:<25}: \0" for v in labels).encode("utf-16le")
        self.assertEqual(list(inspect["tester_labels"](data)), labels)
        self.assertEqual(len(inspect["parameter_labels"](data)[1]), 107)


class NativeEncoder(unittest.TestCase):
    def test_tyre_display_fixtures(self):
        sample = runpy.run_path(str(TOOL.with_name("check_tyres.py")))["tyre_sample"]
        for phase, wear, temp, compound in [
            (0, 2000, 80000, 2), (1, 7000, 105000, 1),
            (2, 200, 93000, 2), (3, 200, 105000, 2)
        ]:
            for group in range(4):
                p = sample(phase, group)
                self.assertEqual((len(p), p[:4], p[7], p[60]), (80, b"DRV2", group, compound))
                self.assertEqual(struct.unpack_from("<Hi", p, 62), (wear, temp))
                self.assertEqual(struct.unpack_from("<H", p, 8)[0] * 10, wear)

    def run_portable(self, implementation, test, data=b"", extras=()):
        source = TOOL.parents[1] / "native" / implementation
        tests = Path(__file__).resolve().with_name(test)
        with tempfile.TemporaryDirectory(prefix="SF1000 test ") as tmp:
            binary = Path(tmp) / ("verify.exe" if os.name == "nt" else "verify")
            if os.name == "nt":
                # Run in an x64 Visual Studio Developer shell.
                command = ["cl", "/nologo", "/std:c11", "/W4", "/WX", f"/Fe{binary}"]
            else:
                command = [
                    "cc", "-std=c99", "-Wall", "-Wextra", "-Wconversion",
                    "-pedantic", "-Werror", "-o", str(binary),
                ]
            subprocess.run(
                [*command, str(source), *(str(source.parent / x) for x in extras), str(tests)],
                cwd=tmp, check=True, timeout=60
            )
            subprocess.run([str(binary)], input=data, check=True, timeout=10)

    def test_portable_c99(self):
        self.run_portable("telemetry.c", "sf1000_telemetry.c")

    def test_racing_feedback(self):
        self.run_portable("tsxw_effects.c", "sf1000_race.c", extras=("telemetry.c",))

    @unittest.skipUnless(sys.platform == "darwin", "macOS HID")
    def test_racing_requires_local_game(self):
        with tempfile.TemporaryDirectory(prefix="SF1000 Race ") as tmp:
            display = Path(tmp) / "sf1000"
            subprocess.run(["sh", "sf1000/tools/build_display.sh", display],
                           cwd=TOOL.parents[2], check=True, timeout=60)
            race = display.with_name("tsxw-race")
            for args in [[], ["--drive", "0", "spring"], ["--drive", str(os.getpid()), "firm"],
                         ["--demo"], ["--live"], ["--drive", str(os.getpid()), "spring"],
                         ["--drive", str(os.getpid()), "collision"]]:
                with self.subTest(args=args):
                    result = subprocess.run([race, *args], input=b"", capture_output=True, timeout=5)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(result.stdout, (b"", b"end focus 0 0 0 0 0 0 0 0 0 0 -1 -1 0 0\n"))
            # The ordinary executable has no raw motor encoder or racing mode.
            symbols = subprocess.check_output(["nm", display], text=True)
            self.assertNotIn("_tsxw_encode", symbols)
            result = subprocess.run([display, "--drive", str(os.getpid()), "spring"],
                                    input=b"", capture_output=True, timeout=5)
            self.assertEqual(result.returncode, 2)

    def test_isolated_force_encoder(self):
        # Expected bytes only. No transport code is linked into this executable.
        with (REFERENCE / "force.csv").open(newline="", encoding="ascii") as stream:
            reports = "".join(row["report_hex"] + "\n" for row in csv.DictReader(stream))
        self.run_portable("tsxw_effects.c", "sf1000_effects.c", reports.encode("ascii"))

    @unittest.skipUnless(os.name == "nt", "Windows HID executable")
    def test_windows_invalid_arguments_before_device_access(self):
        native = TOOL.parents[1] / "native"
        with tempfile.TemporaryDirectory(prefix="SF1000 CLI ") as tmp:
            binary = Path(tmp) / "sf1000.exe"
            subprocess.run(
                ["cl", "/nologo", "/std:c11", "/W4", "/WX", "/O2",
                 str(native / "windows.c"), str(native / "telemetry.c"),
                 f"/Fe{binary}", "hid.lib", "cfgmgr32.lib", "bcrypt.lib"],
                cwd=tmp, check=True, timeout=60,
            )
            for args in [
                "", "--demo extra", "--show 9 100 5000 50 7",
                "--show 3 -1 5000 50 7", "--show 3 123 65536 50 7",
                "--show 3 123 5000 101 7", "--show 3 123 5000 50 16",
            ]:
                with self.subTest(args=args):
                    result = subprocess.run(
                        [str(binary), *args.split()], capture_output=True, timeout=5
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(b"--show", result.stderr)


    @unittest.skipUnless(os.name == "nt", "DirectInput helper")
    def test_windows_force_rejects_invalid_commands(self):
        source = TOOL.parents[1] / "native/force_windows.c"
        with tempfile.TemporaryDirectory(prefix="SF1000 FFB ") as tmp:
            binary = Path(tmp) / "sf-force.exe"
            subprocess.run(
                ["cl", "/nologo", "/std:c11", "/W4", "/WX", str(source),
                 f"/Fe{binary}", "dinput8.lib", "dxguid.lib", "user32.lib"],
                cwd=tmp, check=True, timeout=60,
            )
            # No valid nonzero command is ever offered to a physical device.
            for spring, damper, bump, period, status in [
                (0, 0, 0, 0, 0), (801, 0, 0, 0, 1), (0, 201, 0, 0, 1),
                (0, 0, 801, 70, 1), (0, 0, 100, 49, 1), (0, 0, 100, 81, 1),
                (0, 0, 0, 70, 1),
            ]:
                result = subprocess.run(
                    [binary, "--force", str(os.getpid())],
                    input=struct.pack("<4s4H", b"FFB2", spring, damper, bump, period), timeout=5,
                )
                self.assertEqual(result.returncode, status)
                trace = binary.with_suffix(".log").read_text()
                self.assertIn("Acquisitions=0 updates=0", trace)

            result = subprocess.run(
                [binary, "--force", str(os.getpid()), "--firm"], input=b"FFB2" + bytes(8), timeout=5
            )
            self.assertEqual(result.returncode, 0)
            trace = binary.with_suffix(".log").read_text()
            self.assertIn("profile=firm limit=1600 damper limit=200", trace)
            self.assertIn("Acquisitions=0 updates=0", trace)

    @unittest.skipUnless(sys.platform == "darwin", "macOS HID and ForceFeedback")
    def test_macos_build_and_reject_invalid_args(self):
        native = TOOL.parents[1] / "native"
        with tempfile.TemporaryDirectory(prefix="SF1000 Mac ") as tmp:
            binary = Path(tmp) / "sf1000"
            subprocess.run(
                ["xcrun", "clang", "-std=gnu11", "-Wall", "-Wextra",
                 "-Wno-deprecated-declarations", str(native / "macos.m"),
                 str(native / "telemetry.c"), "-o", str(binary), "-framework", "AppKit",
                 "-framework", "CoreFoundation", "-framework", "IOKit",
                 "-framework", "ForceFeedback"], cwd=tmp, check=True, timeout=60,
            )
            for args in [[], ["--force", "0"], ["--live", "extra"], ["--demo", "extra"],
                         ["--probe", "--demo"], ["--probe-force", "--live"], ["--dem"]]:
                with self.subTest(args=args):
                    result = subprocess.run([binary, *args], capture_output=True, timeout=5)
                    self.assertEqual(result.returncode, 2)

    @unittest.skipUnless(sys.platform == "darwin", "macOS HID standalone experiment")
    def test_bench_helper_rejects_unattended_launch(self):
        native = TOOL.parents[1] / "native"
        with tempfile.TemporaryDirectory(prefix="TS-XW offline ") as tmp:
            binary = Path(tmp) / "tsxw-kerb"
            subprocess.run(
                ["xcrun", "clang", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                 "-Wno-deprecated-declarations", str(native / "bench_macos.m"),
                 str(native / "tsxw_effects.c"), "-o", str(binary), "-framework", "AppKit",
                 "-framework", "CoreFoundation", "-framework", "IOKit"],
                cwd=tmp, check=True, timeout=60,
            )
            for args in [[], ["--run"], ["--demo"], ["--force"], ["--probe", "extra"],
                         ["--rumble"], ["--rumble", "1"], ["--rumble", "--probe", "extra"],
                         ["--steering"], ["--steering", "--spring"], ["--steering", "DAMPER"],
                         ["--steering", "--probe", "--force"], ["--steering", "--steering"]]:
                with self.subTest(args=args):
                    result = subprocess.run(
                        [binary, *args], input=b"SPRING\n", capture_output=True, timeout=5
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(b"local Terminal", result.stderr)
            for pid in ["0", "-1", "1234s", "invalid"]:
                with self.subTest(pid=pid):
                    result = subprocess.run([binary, "--drive", pid], input=b"S", capture_output=True, timeout=5)
                    self.assertEqual(result.returncode, 2)
            self.assertFalse(list(Path(tmp).glob("*.log")))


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

    windows_header = struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 249)

    @staticmethod
    def usbpcap_record(report, bus=1, device=9, info=0, ep=1, transfer=1):
        header = struct.pack(
            "<HQIHBHHBBI", 27, 0, 0, 9, info, bus, device, ep, transfer, len(report)
        )
        size = len(header) + len(report)
        return struct.pack("<IIII", 0, 0, size, size) + header + report

    def test_usbpcap_filters_by_address_direction_and_transfer(self):
        report = self.report(self.classic)
        data = self.windows_header + b"".join(
            self.usbpcap_record(report, **kwargs)
            for kwargs in [
                dict(bus=2), dict(device=3), dict(ep=0x81), dict(info=1),
                dict(transfer=2), dict(transfer=3), dict(ep=0), dict(ep=2),
            ]
        )
        read = inspect["usbpcap_reports"]
        self.assertEqual(list(read(io.BytesIO(data), 1, 9)), [])
        data += self.usbpcap_record(report) + self.usbpcap_record(bytes(8))
        with redirect_stdout(io.StringIO()) as out:
            inspect["inspect_reports"](io.BytesIO(data), usbpcap=(1, 9))
        self.assertEqual(out.getvalue(), "     1  classic field prefix\n     1  other report\n")

    def test_multi_report_messages(self):
        read = inspect["display_messages"]
        # Synthetic multi-report payload with a short final fragment.
        message = bytearray(b"\xd0\x63\x46\x00\0\0" + b"\x54\x07\x01\x00" * 16)
        struct.pack_into("<H", message, 4, inspect["display_checksum"](message))
        for width in (8, 32):
            parts = [self.report(message[i:i + width]) for i in range(0, len(message), width)]
            self.assertEqual(list(read(parts * 2)), [message, message])
            for invalid in [
                parts[:-1], parts[1:], parts[:1] + [bytes(64)] + parts[1:],
                parts[:-1] + [self.report(b"\xff" * 7)],
                [parts[0][:-1] + b"x"] + parts[1:],
                [self.report(message[:33])], [self.report(b"")],
            ]:
                with self.assertRaises(ValueError):
                    list(read(invalid))
        corrupted = bytearray(parts[-1])
        corrupted[4] ^= 1
        with self.assertRaisesRegex(ValueError, "checksum"):
            list(read(parts[:-1] + [corrupted]))

    def test_usbpcap_invalid_records_produce_no_partial_output(self):
        record = self.usbpcap_record(self.report(self.classic))
        valid = self.windows_header + record
        for data in [
            self.pcap_header + record, valid + record[:-1],
            valid + record[:16] + b"\x1c" + record[17:],
            valid + record[:39] + struct.pack("<I", 32) + record[43:],
        ]:
            with redirect_stdout(io.StringIO()) as out, self.assertRaises(ValueError):
                inspect["inspect_reports"](io.BytesIO(data), usbpcap=(1, 9))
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
