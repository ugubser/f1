"""Read cached macOS HID properties or inspect a local Thrustmaster SDK directory.

Never opens a controller, loads a DLL, executes a test app or uses the network.
"""

import argparse
import plistlib
import re
import subprocess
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
    parser.add_argument(
        "--sdk-dir",
        type=Path,
        help="Inspect a local tmsdk folder instead of the Mac registry.",
    )
    args = parser.parse_args()
    try:
        if args.sdk_dir:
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
