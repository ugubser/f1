"""Exercise both SF1000 shortcuts with fake Godot, ping and ARP on a private HOME."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "sf1000"
PROFILE = Path("Library/Application Support/Godot/app_userdata/F1 Replay - Monaco")
MAC = "02-00-00-01-0A-FE"


class Companion(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="Drive SF1000 ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.kit = self.root / "companion"
        self.home = self.root / "normal home"
        (self.kit / "tools").mkdir(parents=True)
        (self.home / PROFILE).mkdir(parents=True)
        self.prefs = self.home / PROFILE / "viewer-drive.cfg"
        self.prefs.write_text("calibrated")
        (self.home / PROFILE / "viewer.cfg").write_text("private")
        for pattern in ("*.command", "tools/*.sh", "tools/*.gd"):
            for src in SOURCE.glob(pattern):
                shutil.copy2(src, self.kit / src.relative_to(SOURCE))
        self.pair = self.kit / "tools/wheel.local"
        self.calls = self.root / "calls"
        pack = self.root / "data pack.pck"
        pack.touch()
        self.env = {
            "PATH": f"{self.root}:/usr/bin:/bin",
            "HOME": str(self.home),
            "TMPDIR": f"{self.root}///",
            "CALLS": str(self.calls),
            "DRIVE_PACK": str(pack),
            "GODOT": str(self.root / "editor"),
            # The launchers must discard inherited display settings.
            "DRIVE_DISPLAY": "192.168.1.200",
            "DRIVE_DISPLAY_REQUESTED": "1",
        }
        self.executable("ping", 'echo "ping $*" >> "$CALLS"; exit 1')
        self.executable(
            "arp",
            """
echo "arp $*" >> "$CALLS"
echo "? ($2) at ${DEVICE:-2:0:0:1:a:fe} on en0 ifscope [ethernet]"
""",
        )
        self.executable(
            "editor",
            """
test "$1" = --main-pack
test "$2" = "$DRIVE_PACK"
test "$3" = --script
test "$4" = "$PWD/tools/observe.gd"
test "$HOME" = "$(cd "$HOME" && pwd -P)"
data="$HOME/Library/Application Support/Godot/app_userdata/F1 Replay - Monaco"
test "$(cat "$data/viewer-drive.cfg")" = calibrated
test ! -e "$data/viewer.cfg"
test "$DRIVE_CHECK_LOG" = "$PWD/Drive pauses.log"
echo changed > "$data/viewer-drive.cfg"
echo cached > "$data/shader_cache/item"
echo "test ${DRIVE_DISPLAY:-off} ${DRIVE_DISPLAY_REQUESTED:-0}" >> "$CALLS"
exit "${RESULT:-0}"
""",
        )

    def executable(self, name, body):
        file = self.root / name
        file.write_text("#!/bin/sh\nset -eu\n" + body + "\n")
        file.chmod(0o700)

    def launch(self, name="Drive with SF1000"):
        self.calls.write_text("")
        run = subprocess.run(
            [self.kit / (name + ".command")],
            check=False,
            env=self.env,
            cwd=self.root,
            stdin=subprocess.DEVNULL,
            text=True,
            capture_output=True,
            timeout=5,
        )
        self.assertEqual(run.returncode, int(self.env.get("RESULT", 0)), run.stderr)
        self.assertFalse(run.stderr, run.stderr)
        self.assertEqual(self.prefs.read_text(), "calibrated")
        self.assertFalse(list(self.root.glob("drive-check.*")))
        self.assertTrue((self.kit / "Cache/0.48.0/shader_cache/item").is_file())
        return self.calls.read_text().splitlines()

    def test_trace_leaves_network_alone_even_when_paired(self):
        self.pair.write_text(f"192.168.1.5 {MAC}\n")
        self.assertEqual(self.launch("Trace Drive"), ["test off 0"])

    def test_missing_or_invalid_pairing(self):
        self.assertEqual(self.launch(), ["test off 1"])
        for invalid in (
            "",
            "host",
            "203.0.113.2",
            "127.0.0.1",
            "192.168.1.255",
            "192.168.1.1.1",
            "192.168.001.3",
            "10.0.0.256",
            "172.32.1.1",
        ):
            with self.subTest(address=invalid):
                self.pair.write_text(f"{invalid} {MAC}\n")
                self.assertEqual(self.launch(), ["test off 1"])
        self.pair.write_text("192.168.1.5 malformed\n")
        self.assertEqual(self.launch(), ["test off 1"])

    def test_only_paired_neighbour(self):
        for ip in ("10.0.0.8", "172.16.1.2", "192.168.1.5"):
            self.pair.write_text(f"{ip} {MAC}")
            calls = self.launch()
            self.assertEqual(len(calls), 3)
            self.assertTrue(calls[0].endswith(" " + ip))
            self.assertEqual(calls[1:], [f"arp -n {ip}", f"test {ip} 1"])
        self.env["DEVICE"] = "2:0:0:1:a:ff"
        self.assertEqual(self.launch()[-1], "test off 1")

    def test_profile_cleaned_after_engine_failure(self):
        self.env["RESULT"] = "17"
        self.assertEqual(self.launch(), ["test off 1"])


if __name__ == "__main__":
    unittest.main()
