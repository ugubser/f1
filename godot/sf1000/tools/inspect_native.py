"""Inspect cached Mac HID properties, local SDK files or exported display reports.

Never opens a controller, loads a DLL, executes a test app or uses the network.
"""

import argparse
import collections
import plistlib
import re
import struct
import subprocess
import sys
import textwrap
from pathlib import Path

# Match the candidate IDs in drive/wheel.gd. A base ID cannot identify the rim.
TS_XW = {0xB691, 0xB692, 0xB693, 0xB696}
SDK_FILE = re.compile(
    r"tm_(?:api_lib_(?:x86|x64)\.dll|sdk_(?:win|api_lib)_(?:testapp|multidev)_(?:x86|x64)\.exe)",
    re.IGNORECASE,
)


def wheels(registry):
    """Only publish properties shared by a model. Omit names, ports and serials."""
    nodes = plistlib.loads(registry) if registry.strip() else []
    if isinstance(nodes, dict):
        nodes = [nodes]
    for device in nodes:
        product = device.get("ProductID")
        if device.get("VendorID") != 0x044F or product not in TS_XW:
            continue
        yield (
            f"044f:{product:04x}  HID usage page {device.get('PrimaryUsagePage', '?')}, "
            f"usage {device.get('PrimaryUsage', '?')}, "
            f"max output report {device.get('MaxOutputReportSize', '?')} bytes"
        )


def display_checksum(message):
    """Independent check of exported messages. Skip the two checksum bytes."""
    value = 0
    for byte in message[:4] + message[6:]:
        value ^= byte
        for _ in range(8):
            value = (value >> 1) ^ (0x8005 if value & 1 else 0)
    return value


def classify_report(report):
    """Recognise the candidate envelope. Never interpret or replay other commands."""
    if len(report) != 64:
        return "wrong size"
    if report[:2] != b"\x60\x00":
        return "other report"
    for offset in range(2, 57):
        if report[offset] != 0x42 or report[offset + 2 : offset + 4] != b"\xd0\x63":
            continue
        size = report[offset + 1]
        end = offset + 2 + size
        data = report[offset + 2 : end]
        if size < 6 or end > 64 or int.from_bytes(data[2:4], "little") != size:
            return "bad display length"
        if display_checksum(data) != int.from_bytes(data[4:6], "little"):
            return "bad display checksum"
        if offset != 2 or any(report[end:]):
            return "display with other bytes"
        if size == 6:
            return "idle"
        if data[6] == 0x13:
            # An unchanged compact snapshot can consist of a count alone.
            if size == 9:
                return "compact count only"
            if (
                size > 12
                and data[9] == 0x60
                and int.from_bytes(data[10:12], "little") == size - 9
            ):
                return "compact group"
            return "other display message"
        at = 6
        while at < size:
            width = {0x43: 1, 0x54: 2, 0x46: 4}.get(data[at])
            if not width or at + 2 + width > size:
                return "other display message"
            at += 2 + width
        return "classic fields"
    return "other report"


def hex_reports(lines):
    """One pre-filtered HID output report per hex line."""
    for line in lines:
        if not line.strip():
            continue
        try:
            yield bytes.fromhex(line.decode("ascii").replace(":", " "))
        except ValueError:
            yield None


def qemu_reports(stream):
    """Read QEMU's per-device PCAP (hw/usb/pcap.c). Ignore input and control data."""
    header = stream.read(24)
    if len(header) != 24:
        raise ValueError("Incomplete PCAP header.")
    magic, major, minor, _, _, snaplen, link = struct.unpack("<IHHIIII", header)
    if (magic, major, minor, link) != (0xA1B2C3D4, 2, 4, 220):
        raise ValueError("Expected a little-endian QEMU USB PCAP, link type 220.")
    # QEMU 10.2 allows 4096 bytes of control data plus a 64-byte USB header.
    if not 128 <= snaplen <= 4160:
        raise ValueError("Unexpected QEMU capture size.")
    while record := stream.read(16):
        if len(record) != 16:
            raise ValueError("Incomplete PCAP record header.")
        _, _, size, original = struct.unpack("<IIII", record)
        if not 64 <= size <= snaplen or size > original:
            raise ValueError("Invalid USB record length.")
        packet = stream.read(size)
        if len(packet) != size:
            raise ValueError("Incomplete USB record.")
        # Only interrupt OUT submissions carry the display report. Do not
        # double count completions or inspect any controller input.
        if packet[8:10] != b"S\x01" or not 1 <= packet[10] <= 15:
            continue
        length, captured = struct.unpack_from("<II", packet, 32)
        if length == 64 and packet[15] == ord("="):
            if size != 128 or captured != size or original != size:
                raise ValueError("Incomplete 64-byte interrupt OUT report.")
            yield packet[64:]


def inspect_reports(lines, *, qemu=False):
    """Print only aggregate counts. Never print any captured bytes."""
    reports = qemu_reports(lines) if qemu else hex_reports(lines)
    counts = collections.Counter(
        "invalid hex" if report is None else classify_report(report)
        for report in reports
    )
    if not counts:
        if qemu:
            raise ValueError("No 64-byte interrupt OUT reports in this capture.")
        raise ValueError("No exported reports on standard input.")
    for kind, n in sorted(counts.items()):
        print(f"{n:6}  {kind}")


def exports(headers):
    # Do not mistake Windows imports (e.g. drawing the PC window) for wheel APIs.
    table = headers.partition("Export Table:")[2]
    return re.findall(r"^[ \t]*\d+[ \t]+0x[\da-fA-F]+[ \t]+(\S+)", table, re.MULTILINE)


def parameter_labels(data):
    """Both testers pad names to 25 columns. Ignore abbreviated v2 names ending in a dot."""
    basic, extended = set(), set()
    for item in data.decode("utf-16le", "ignore").split("\0"):
        label = item.replace("%%", "%")
        if len(label) != 27 or not label.endswith(": "):
            continue
        name = label[:-2].rstrip()
        if re.fullmatch(r"[A-Z][A-Za-z0-9.() %/-]+", name):
            basic.add(name)
        elif re.fullmatch(r"[a-z][a-z0-9_]+", name):
            extended.add(name)
    return sorted(basic), sorted(extended)


def show(title, values):
    print(f"  {title} ({len(values)})")
    print(
        textwrap.fill(
            ", ".join(values) or "none recognised",
            initial_indent="    ",
            subsequent_indent="    ",
            width=92,
        )
    )


def inspect_sdk(folder):
    files = sorted(
        p for p in folder.iterdir() if SDK_FILE.fullmatch(p.name) and p.is_file()
    )
    if not files:
        raise ValueError(
            "No recognised TM API library or test program in this directory."
        )
    for file in files:
        result = subprocess.run(
            [
                "/usr/bin/xcrun",
                "llvm-objdump",
                "--private-headers",
                str(file.resolve()),
            ],
            check=True,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=15,
        )
        print(file.name)
        show("Named exports", exports(result.stdout))
        if "testapp" in file.name.lower():
            basic, extended = parameter_labels(file.read_bytes())
            print("  Test UI labels only. Support varies by device.")
            show("Basic labels", basic)
            show("Complete v2 labels", extended)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--sdk-dir",
        type=Path,
        help="Inspect a local tmsdk folder instead of the Mac registry.",
    )
    mode.add_argument(
        "--reports",
        action="store_true",
        help="Count display messages in 64-byte USB output reports, one hex line per report on stdin.",
    )
    mode.add_argument(
        "--qemu-pcap",
        type=Path,
        help="Count 64-byte interrupt OUT messages in a QEMU wheel-only USB PCAP.",
    )
    args = parser.parse_args()
    try:
        if args.reports:
            inspect_reports(sys.stdin.buffer)
        elif args.qemu_pcap:
            with args.qemu_pcap.open("rb") as stream:
                inspect_reports(stream, qemu=True)
        elif args.sdk_dir:
            inspect_sdk(args.sdk_dir)
        else:
            result = subprocess.run(
                ["/usr/sbin/ioreg", "-a", "-l", "-r", "-c", "IOHIDDevice", "-w", "0"],
                check=True,
                capture_output=True,
                timeout=10,
            )
            print("\n".join(wheels(result.stdout)) or "No TS-XW candidate found.")
    except (
        OSError,
        ValueError,
        plistlib.InvalidFileException,
        subprocess.SubprocessError,
    ) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
