"""Opt-in native display test. No motor helper, controller input or game state."""
import os
import struct
import subprocess
import time
from pathlib import Path


STEPS = [(20, 80, 2), (70, 105, 1), (2, 93, 2), (2, 105, 2)]


def tyre_sample(phase, group):
    """Use speed as an easy visual reference for the requested wear percentage."""
    packet = bytearray(80)
    percent, temperature, compound = STEPS[phase]
    struct.pack_into("<4scBBBH", packet, 0, b"DRV2", b"7" if phase == 1 else b"2",
                     0, 0, group, percent * 10)
    struct.pack_into("<iii", packet, 44, -1, -1, -(1 << 31))
    struct.pack_into("<BBHi", packet, 60, compound, 0, percent * 100, temperature * 1000)
    return packet


def main():
    helper = Path(__file__).resolve().parents[2] / "build" / ("sf1000.exe" if os.name == "nt" else "sf1000")
    subprocess.run([helper, "--probe"], check=True)
    print("Display only. Select the tyre page with E5/E6. Ctrl+C stops the test.")
    with subprocess.Popen([helper, "--live"], stdin=subprocess.PIPE) as process:
        start = time.monotonic()
        previous = -1
        group = 0
        try:
            while (elapsed := time.monotonic() - start) < 8 * len(STEPS):
                phase = int(elapsed // 8)
                if phase != previous:
                    wear, temp, compound = STEPS[phase]
                    name = "SOFT" if compound == 1 else "MEDIUM"
                    print(f"{wear:2} km/h   {name:6}   {temp:3} C   Wheel {100-wear}% left   "
                          f"Drive {wear}% worn", flush=True)
                    previous = phase
                process.stdin.write(tyre_sample(phase, group))
                process.stdin.flush()
                group = (group + 1) % 4
                time.sleep(.05)
        except KeyboardInterrupt:
            pass
        finally:
            process.stdin.close()
    return process.returncode


if __name__ == "__main__":
    raise SystemExit(main())
