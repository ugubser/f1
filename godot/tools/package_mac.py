"""Build the arm64 Drive and standalone input-check downloads with Godot 4.8."""

import argparse
import json
import os
import plistlib
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from drive_data import (
    check_calendar,
    check_performance,
    check_settings,
    read_reviewed,
    registry,
)

ROOT = Path(__file__).resolve().parents[1]
GODOT = os.getenv("GODOT", "godot")
PROJECT = (ROOT / "project.godot").read_text()
VERSION = re.search(r'config/version="([^"]+)"', PROJECT)[1]
TARGET = "aarch64-apple-darwin"
TOOLS = "Wheel Tools/"


def export(project, archive):
    command = [GODOT, "--headless", "--path", str(project)]
    subprocess.run(command + ["--editor", "--import"], check=True)
    subprocess.run(command + ["--export-release", "macOS", str(archive)], check=True)


def build_check(work):
    # A minimal pack runs the same SDL backend without loading art or the API.
    project = work / "check"
    for name in (
        "panel.gd",
        "drive/wheel.gd",
        "icon.svg",
        "tools/check_wheel.gd",
        "tools/check_wheel.tscn",
    ):
        (project / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, project / name)
    settings = PROJECT.replace("F1 Replay - Monaco", "Wheel Check")
    settings = settings.replace("res://main.tscn", "res://tools/check_wheel.tscn")
    (project / "project.godot").write_text(settings)
    preset = (ROOT / "export_presets.cfg").read_text()
    preset = re.sub(
        r"^((?:include|exclude)_filter)=.*$", r'\1=""', preset, flags=re.MULTILINE
    )
    # Only the full game can send telemetry. The USB checker stays offline.
    preset = re.sub(
        r"^application/additional_plist_content=.*$", "", preset, flags=re.MULTILINE
    )
    preset = preset.replace("com.tribecans.f1.monaco", "com.tribecans.f1.wheel-check")
    (project / "export_presets.cfg").write_text(preset)
    archive = work / "WheelCheck.zip"
    export(project, archive)
    return archive


def build_helper(work):
    # Cargo reports the exact library artifacts used on the target platform.
    command = [
        "cargo",
        "build",
        "--locked",
        "--release",
        "--target",
        TARGET,
        "--message-format=json-render-diagnostics",
    ]
    records = subprocess.check_output(command, cwd=ROOT / "tools/tsxw", text=True)
    notices = []
    helper = None
    for record in map(json.loads, records.splitlines()):
        if record.get("reason") != "compiler-artifact":
            continue
        if record["target"]["name"] == "tsxw-start":
            helper = Path(record["executable"])
        elif "lib" in record["target"]["kind"]:
            crate = Path(record["manifest_path"]).parent
            license_file = next(
                crate / name
                for name in ("LICENSE-MIT", "LICENSE")
                if (crate / name).is_file()
            )
            notices.append(crate.name + "\n" + license_file.read_text())
    if not helper or not notices:
        raise RuntimeError("Missing startup helper or notices")
    rust = Path(
        subprocess.check_output(["rustc", "--print", "sysroot"], text=True).strip()
    )
    notices.append(
        "Rust standard library\n"
        + (rust / "share/doc/rust/licenses/MIT.txt").read_text()
    )
    engine = (ROOT / "THIRD_PARTY.txt").read_text()
    notices.append(engine[engine.index("Godot Engine\n") :])
    path = work / "Notices.txt"
    path.write_text("\n\n".join(notices))
    return helper, path


def build_display(work, game):
    # Without a deployment target, clang can require the build Mac's OS even
    # when the exported Godot application supports an older Apple silicon Mac.
    with zipfile.ZipFile(game) as bundle:
        info = next(
            name
            for name in bundle.namelist()
            if name.endswith(".app/Contents/Info.plist") and name.count("/") == 2
        )
        app = plistlib.loads(bundle.read(info))
    arm64 = app.get("LSMinimumSystemVersionByArchitecture", {}).get("arm64")
    version = arm64 or app["LSMinimumSystemVersion"]
    target = ".".join(str(int(part)) for part in version.split("."))
    display = work / "sf1000"
    subprocess.run(
        ["sh", "sf1000/tools/build_display.sh", str(display)],
        cwd=ROOT,
        env={**os.environ, "MACOSX_DEPLOYMENT_TARGET": target},
        check=True,
    )
    return display


def add_checks(output, check, helper, notices):
    for name in ("Check Wheel.command", "Prepare TS-XW.command", "TS-XW.txt"):
        output.write(ROOT / name, name)
    output.write(helper, TOOLS + helper.name)
    output.write(notices, TOOLS + notices.name)
    with zipfile.ZipFile(check) as app:
        for entry in app.infolist():
            data = app.read(entry)
            entry.filename = TOOLS + entry.filename
            output.writestr(entry, data)


def game_launchers(sync=False):
    """Keep Finder and source launches on the same reviewed circuit list."""
    files = [
        "Drive Monza",
        "Drive TS-XW",
        "Drive with SF1000",
        "Drive with SF1000 USB",
        "Review Visuals",
    ]
    studies, drive = registry(ROOT / "art")
    grids = {}
    for item in drive:
        study = studies[item["study"]]
        slug = study["slug"]
        label = item["label"]
        directory = ROOT / "art" / slug
        check_settings(read_reviewed(directory / "course.json"), study["session"])
        if slug != "monaco":
            surface = directory / "drive.json"
            if not surface.is_file():
                raise ValueError(f"Missing driving surface for {label}")
            read_reviewed(surface)
        for asset in ("grand_prix", "opponents"):
            source = directory / f"{asset}.json"
            data = read_reviewed(source)
            if data["session"] != study["session"]:
                raise ValueError(f"Incompatible {source.name} for {label}")
            if asset == "opponents":
                grids[data["session"]] = data["grid"]
        for suffix, options in [
            ("", ""),
            (" with SF1000", " --wheel --sf1000"),
            (" with SF1000 USB", " --wheel --sf1000-usb"),
        ]:
            if slug == "monza" and not suffix:
                continue  # This is the shared launcher itself.
            name = "Drive " + label + suffix
            if name in files:
                raise ValueError("Duplicate shortcut " + name)
            path = ROOT / (name + ".command")
            content = (
                "#!/bin/sh\n"
                "# Generated by tools/package_mac.py --sync-launchers.\n"
                + (
                    "# Keep clear of the wheel during startup calibration.\n"
                    if options
                    else ""
                )
                + 'set -eu\ncd "$(dirname "$0")"\n'
                + f'exec sh "./Drive Monza.command" --circuit {slug}{options} "$@"\n'
            )
            if sync:
                path.write_text(content)
                path.chmod(0o755)
            elif (
                not path.is_file()
                or path.read_text() != content
                or not os.access(path, os.X_OK)
            ):
                raise ValueError(
                    f"Run tools/package_mac.py --sync-launchers to update {name}"
                )
            files.append(name)
    if not sync:
        check_calendar(ROOT / "art", grids)
        check_performance(ROOT / "art", grids)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "build")
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument(
        "--sync-launchers",
        action="store_true",
        help="regenerate the Finder shortcuts only",
    )
    args = parser.parse_args()
    if args.sync_launchers:
        game_launchers(sync=True)
        return
    launchers = [] if args.check_only else game_launchers()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="f1-mac-", dir=out) as tmp:
        work = Path(tmp)
        # The default output is inside the source tree. Keep the temporary
        # checker project out of the main game's import scan.
        (work / ".gdignore").touch()
        helper, notices = build_helper(work)
        check = build_check(work)
        small = work / f"TS-XW-Check-{VERSION}-macOS.zip"
        with zipfile.ZipFile(small, "w", zipfile.ZIP_DEFLATED) as package:
            add_checks(package, check, helper, notices)
        small.replace(out / small.name)
        if not args.check_only:
            full = work / f"F1-Drive-{VERSION}-macOS.zip"
            export(ROOT, full)
            display = build_display(work, full)
            with zipfile.ZipFile(full, "a", zipfile.ZIP_DEFLATED) as package:
                add_checks(package, check, helper, notices)
                package.write(display, TOOLS + display.name)
                package.write(work / "tsxw-race", TOOLS + "tsxw-race")
                for name in launchers:
                    package.write(ROOT / (name + ".command"), name + ".command")
            full.replace(out / full.name)


if __name__ == "__main__":
    main()
