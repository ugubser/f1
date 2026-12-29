#!/usr/bin/env python3
"""No HID or device libraries. Exercise the actual two-way Godot pipe."""
import os
import struct
import sys
import time

assert sys.argv[1:3] == ["--drive", str(os.getppid())]
mode = ["spring", "damper", "kerb"].index(sys.argv[3]) + 1
scenario = os.environ.get("SF1000_RACE_CASE", "ok")
peak = effects = count = 0
with open(os.environ["SF1000_RACE_RECORDS"], "ab", buffering=0) as records:
    while True:
        print(f"q {count+1} {peak} {effects}", flush=True)
        first = sys.stdin.buffer.read(1)
        if not first or first == b"X":
            break
        frame = first + sys.stdin.buffer.read(91)
        kind, seq, target, effect, rolling = struct.unpack_from("<4sIHBB", frame)
        assert kind == b"RAC1" and seq == count + 1 and effect == mode and rolling < 2
        assert frame[12:16] == b"DRV2" and len(frame) == 92
        assert 0 <= target <= [800, 200, 333][mode-1]
        if target:
            assert rolling and frame[16] in b"12345678" and not (frame[73] & 3)
            assert struct.unpack_from("<H", frame, 20)[0] >= 288
            effects += 1
        peak = max(peak, target)
        count += 1
        records.write(frame)
        if scenario == "lost":
            sys.exit(1)
        if scenario == "slow":
            time.sleep(2)
            sys.exit(1)
        if scenario == "late":
            print(f"end timeout {peak} {effects} {count}", flush=True)
            sys.exit(1)
        time.sleep(.016)
reason = "unsafe" if scenario == "unsafe" else "stopped"
print(f"end {reason} {peak} {effects} {count}", flush=True)
