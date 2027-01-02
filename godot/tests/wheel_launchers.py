"""Test Finder launchers in a directory with spaces. No real USB access."""

import json
import os
import plistlib
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


class Launchers(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="Wheel test ")
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        for file in ROOT.glob("*.command"):
            if file.name != "Run Monaco.command":
                shutil.copy2(file, self.folder / file.name)
        self.env = {"PATH": f"{temp.name}:/usr/bin:/bin"}
        self.executable("uname", "echo Darwin")
        self.executable("Wheel Tools/tsxw-start", "echo helper")
        self.executable(
            "F1 Replay - Monaco.app/Contents/MacOS/F1 Replay - Monaco",
            'echo "game $settings $*"',
        )
        self.executable(
            "Wheel Tools/Wheel Check.app/Contents/MacOS/Wheel Check",
            """
echo "check $settings $*"
if [ -n "${SWITCH:-}" ] && [ "$settings" = 1/0/0 ]; then exit 29; fi
if [ -n "${PLAY:-}" ]; then exit 30; fi
""",
        )

    def executable(self, relative, body):
        target = self.folder / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            '#!/bin/sh\nsettings="$SDL_JOYSTICK_IOKIT/$SDL_JOYSTICK_MFI/'
            '$SDL_JOYSTICK_HIDAPI"\n' + body + "\n"
        )
        target.chmod(0o755)

    def launch(self, name, *args):
        return subprocess.check_output(
            [self.folder / (name + ".command"), *args],
            env=self.env,
            text=True,
            timeout=5,
            stdin=subprocess.DEVNULL,
        ).splitlines()

    def test_all_circuit_shortcuts(self):
        launchers = runpy.run_path(str(ROOT / "tools/package_mac.py"))[
            "game_launchers"
        ]()
        catalog = json.loads((ROOT / "art/circuits.json").read_text())
        for item in catalog["drive"]:
            slug = catalog["studies"][item["study"]]["slug"]
            for suffix, flags in [
                ("", ""),
                (" with SF1000", " --wheel --sf1000"),
                (" with SF1000 USB", " --wheel --sf1000-usb"),
            ]:
                name = "Drive " + item["label"] + suffix
                with self.subTest(name=name):
                    self.assertIn(name, launchers)
                    self.assertEqual(
                        self.launch(name, "--windowed"),
                        [f"game 1/0/0 --windowed -- --drive {slug}{flags}"],
                    )

    def test_block_unfinished_mac_course(self):
        launchers = runpy.run_path(str(ROOT / "tools/package_mac.py"))["game_launchers"]
        art = self.folder / "art"
        circuit = art / "miami"
        circuit.mkdir(parents=True)
        catalog = json.loads((ROOT / "art/circuits.json").read_text())
        catalog["drive"] = [d for d in catalog["drive"] if d["study"] == "Miami"]
        (art / "circuits.json").write_text(json.dumps(catalog))
        for asset in ["drive", "grand_prix", "opponents"]:
            shutil.copy2(ROOT / "art/miami" / (asset + ".json"), circuit)
        course = json.loads((ROOT / "art/miami/course.json").read_text())
        with patch.dict(launchers.__globals__, ROOT=self.folder):
            for field, value, error in [
                ("draft", True, "draft"),
                ("session", 9590, "session"),
                ("gantry", None, "course.gantry"),
            ]:
                with (
                    self.subTest(field=field),
                    self.assertRaisesRegex(ValueError, error),
                ):
                    (circuit / "course.json").write_text(
                        json.dumps({**course, field: value})
                    )
                    launchers()
            (circuit / "course.json").write_text(json.dumps(course))
            for name in ("drive", "grand_prix", "opponents"):
                path = circuit / (name + ".json")
                source = path.read_text()
                path.write_text(json.dumps({**json.loads(source), "draft": True}))
                with (
                    self.subTest(name=name),
                    self.assertRaisesRegex(ValueError, "draft"),
                ):
                    launchers()
                path.write_text(source)
            (circuit / "drive.json").unlink()
            with self.assertRaisesRegex(ValueError, "surface"):
                launchers()

    def test_incomplete_team_references(self):
        from drive_data import check_performance

        art = self.folder / "art"
        art.mkdir()
        grid = json.loads((ROOT / "art/monza/opponents.json").read_text())["grid"]
        n, frame = str(grid[0]["number"]), grid[0]["chassis"]
        for file in ("performance", "performance_laps"):
            shutil.copy2(ROOT / "art" / (file + ".json"), art)
        check_performance(art, {9590: grid})
        for file, path, bad in [
            ("performance", ["drivers", n], {}),
            ("performance", ["circuits", "9590", frame], {"pace": 0}),
            ("performance_laps", ["9590", frame], [100000] * 3),
            ("performance_laps", ["9590", frame], [100000, 0, 99000, 90000]),
            ("performance_laps", ["9590", "equal"], []),
            ("performance_laps", ["9590", "equal", 1, 1], [30000, 10000, 90000]),
        ]:
            target = art / (file + ".json")
            source = target.read_text()
            data = obj = json.loads(source)
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            target.write_text(json.dumps(data))
            with (
                self.subTest(path=path),
                self.assertRaisesRegex(ValueError, "performance"),
            ):
                check_performance(art, {9590: grid})
            target.write_text(source)

    def test_season_release_checks(self):
        from drive_data import check_calendar, registry

        art = self.folder / "art"
        art.mkdir()
        studies, drive = registry()
        grids = {}
        for item in drive:
            study = studies[item["study"]]
            path = ROOT / "art" / study["slug"] / "opponents.json"
            grids[study["session"]] = json.loads(path.read_text())["grid"]
        for name in ("season_2024.json", "weekends.json"):
            shutil.copy2(ROOT / "art" / name, art)
        check_calendar(art, grids)
        for name, path, bad in [
            ("season_2024", [0, "session"], 9480),
            ("season_2024", [2, "date"], "1 Mar"),
            ("weekends", ["9472", "practice"], []),
            ("weekends", ["9673", "sprint"], 9506),
            ("weekends", ["9488", "qualifying", "grid"], list(range(20))),
            ("weekends", ["9662", "qualifying", "times", 0], {}),
        ]:
            target = art / (name + ".json")
            source = target.read_text()
            data = obj = json.loads(source)
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            target.write_text(json.dumps(data))
            with self.subTest(path=path), self.assertRaises(ValueError):
                check_calendar(art, grids)
            target.write_text(source)

    def test_packaged_helpers_follow_arm64_game_target(self):
        build = runpy.run_path(str(ROOT / "tools/package_mac.py"))["build_display"]
        archive = self.folder / "Drive.zip"
        # Record both clang invocations from the actual build script.
        self.executable(
            "xcrun",
            'test "$1" = clang || exit 1\n'
            'echo "$MACOSX_DEPLOYMENT_TARGET $*" >> "$RESULT"',
        )
        for arm64, expected in (("13.00", "13.0"), (None, "14.1")):
            with self.subTest(architecture_target=arm64):
                info = {"LSMinimumSystemVersion": "14.1"}
                if arm64:
                    info["LSMinimumSystemVersionByArchitecture"] = {"arm64": arm64}
                with zipfile.ZipFile(archive, "w") as z:
                    z.writestr("Drive.app/Contents/Info.plist", plistlib.dumps(info))
                result = self.folder / "versions"
                result.write_text("")
                env = dict(
                    self.env, RESULT=str(result), MACOSX_DEPLOYMENT_TARGET="27.3"
                )
                with patch.dict(os.environ, env):
                    self.assertEqual(
                        build(self.folder, archive), self.folder / "sf1000"
                    )
                    self.assertEqual(os.environ["MACOSX_DEPLOYMENT_TARGET"], "27.3")
                lines = result.read_text().splitlines()
                self.assertEqual([x.split()[0] for x in lines], [expected, expected])
                self.assertIn("native/macos.m", lines[0])
                self.assertIn("native/race_macos.m", lines[1])

    def test_preserve_joystick(self):
        self.assertEqual(self.launch("Drive Monza"), ["game 1/0/0 -- --drive monza"])
        self.assertEqual(self.launch("Drive Monaco"), ["game 1/0/0 -- --drive monaco"])
        self.assertEqual(
            self.launch("Drive Singapore"), ["game 1/0/0 -- --drive singapore"]
        )
        self.assertEqual(
            self.launch("Drive Singapore", "--wheel", "--sf1000"),
            ["game 1/0/0 -- --drive singapore --wheel --sf1000"],
        )
        self.assertEqual(
            self.launch("Drive Las Vegas"), ["game 1/0/0 -- --drive vegas"]
        )
        self.assertEqual(
            self.launch("Drive Las Vegas", "--wheel"),
            ["game 1/0/0 -- --drive vegas --wheel"],
        )
        self.assertEqual(
            self.launch("Drive Monaco", "--standard"), ["game // -- --drive monaco"]
        )

    def test_baku(self):
        self.assertEqual(self.launch("Drive Baku"), ["game 1/0/0 -- --drive baku"])
        self.assertEqual(
            self.launch("Drive Baku with SF1000", "--standard"),
            ["game // -- --drive baku --wheel --sf1000"],
        )
        self.assertEqual(
            self.launch("Drive Baku with SF1000 USB", "--windowed"),
            ["game 1/0/0 --windowed -- --drive baku --wheel --sf1000-usb"],
        )
        self.executable("sf1000/tools/build_display.sh", 'echo "build $*"')
        self.executable("Run Monaco.command", 'echo "checkout $settings $*"')
        self.assertEqual(
            self.launch("Drive Baku with SF1000 USB"),
            [
                "build build/sf1000",
                "checkout 1/0/0 -- --drive baku --wheel --sf1000-usb",
            ],
        )

    def test_miami(self):
        self.assertEqual(self.launch("Drive Miami"), ["game 1/0/0 -- --drive miami"])
        self.assertEqual(
            self.launch("Drive Miami with SF1000", "--standard"),
            ["game // -- --drive miami --wheel --sf1000"],
        )
        self.assertEqual(
            self.launch("Drive Miami with SF1000 USB", "--windowed"),
            ["game 1/0/0 --windowed -- --drive miami --wheel --sf1000-usb"],
        )

    def test_wheel(self):
        self.assertEqual(
            self.launch("Drive TS-XW", "--windowed"),
            ["game 1/0/0 --windowed -- --drive monaco --wheel"],
        )
        self.assertEqual(
            self.launch("Drive TS-XW", "--standard"),
            ["game // -- --drive monaco --wheel"],
        )
        self.assertEqual(self.launch("Prepare TS-XW"), ["helper"])

    def test_diagnostic(self):
        self.env.update(SWITCH="1", PLAY="1")
        window = "--audio-driver Dummy --windowed --resolution 1080x680"
        self.assertEqual(
            self.launch("Check Wheel"),
            [
                f"check 1/0/0 {window} -- --iokit --can-drive",
                f"check // {window} -- --standard --can-drive",
                "game // -- --drive monaco --wheel",
            ],
        )
        del self.env["SWITCH"]
        self.assertEqual(
            self.launch("Check Wheel")[-1], "game 1/0/0 -- --drive monaco --wheel"
        )
        del self.env["PLAY"]
        (self.folder / "Drive TS-XW.command").unlink()
        self.assertEqual(
            self.launch("Check Wheel"), [f"check 1/0/0 {window} -- --iokit"]
        )

    def test_usb_telemetry(self):
        name = "Drive with SF1000 USB"
        self.assertEqual(
            self.launch(name, "--windowed"),
            ["game 1/0/0 --windowed -- --drive monaco --wheel --sf1000-usb"],
        )
        self.assertEqual(
            self.launch("Drive Las Vegas", "--wheel", "--sf1000-usb"),
            ["game 1/0/0 -- --drive vegas --wheel --sf1000-usb"],
        )
        self.executable("sf1000/tools/build_display.sh", 'echo "build $*"')
        self.executable("Run Monaco.command", 'echo "checkout $settings $*"')
        self.assertEqual(
            self.launch(name),
            [
                "build build/sf1000",
                "checkout 1/0/0 -- --drive monaco --wheel --sf1000-usb",
            ],
        )

    def test_telemetry(self):
        self.assertEqual(
            self.launch("Drive with SF1000", "--windowed"),
            ["game 1/0/0 --windowed -- --drive monaco --wheel --sf1000"],
        )
        self.assertEqual(
            self.launch("Drive with SF1000", "--standard"),
            ["game // -- --drive monaco --wheel --sf1000"],
        )
        self.assertEqual(
            self.launch("Drive Singapore with SF1000", "--windowed"),
            ["game 1/0/0 --windowed -- --drive singapore --wheel --sf1000"],
        )
        self.assertEqual(
            self.launch("Drive Singapore with SF1000", "--standard"),
            ["game // -- --drive singapore --wheel --sf1000"],
        )
        self.assertEqual(
            self.launch("Drive Las Vegas with SF1000", "--windowed"),
            ["game 1/0/0 --windowed -- --drive vegas --wheel --sf1000"],
        )
        self.assertEqual(
            self.launch("Drive Las Vegas with SF1000", "--standard"),
            ["game // -- --drive vegas --wheel --sf1000"],
        )
        # The former companion shortcut now forwards to the normal profile.
        name = "sf1000/Drive with SF1000"
        (self.folder / "sf1000").mkdir()
        shutil.copy2(ROOT / (name + ".command"), self.folder / "sf1000")
        self.executable("Run Monaco.command", 'echo "checkout $settings $*"')
        self.assertEqual(
            self.launch(name), ["checkout 1/0/0 -- --drive monaco --wheel --sf1000"]
        )
        shutil.copy2(ROOT / "sf1000/Trace Drive.command", self.folder / "sf1000")
        self.assertEqual(
            self.launch("sf1000/Trace Drive"),
            ["checkout 1/0/0 -- --drive monaco --wheel"],
        )

    def test_checkout(self):
        self.executable("Run Monaco.command", 'echo "checkout $settings $*"')
        self.assertEqual(
            self.launch("Drive TS-XW"), ["checkout 1/0/0 -- --drive monaco --wheel"]
        )
        self.assertIn(
            "--scene res://tools/check_wheel.tscn -- --iokit --can-drive",
            self.launch("Check Wheel")[0],
        )


if __name__ == "__main__":
    unittest.main()
