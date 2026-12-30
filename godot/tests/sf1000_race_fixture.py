#!/usr/bin/env python3
"""No HID or device libraries. Exercise the actual two-way Godot pipe."""
import os
import struct
import sys
import time

assert sys.argv[1:3] == ["--drive", str(os.getppid())]
mode = ["spring", "damper", "kerb", "all"].index(sys.argv[3]) + 1
scenario = os.environ.get("SF1000_RACE_CASE", "ok")
peak = effects = count = 0
with open(os.environ["SF1000_RACE_RECORDS"], "ab", buffering=0) as records:
    while True:
        print(f"q {count+1} {peak} {effects}", flush=True)
        first = sys.stdin.buffer.read(1)
        if not first or first == b"X":
            break
        frame = first + sys.stdin.buffer.read(95)
        kind, seq, spring, damper, bump, effect, rolling = struct.unpack_from("<4sIHHHBB", frame)
        assert kind == b"RAC2" and seq == count + 1 and effect == mode and rolling < 2
        assert frame[16:20] == b"DRV2" and len(frame) == 96
        assert not spring or (mode in (1, 4) and 333 <= spring <= 800)
        assert not damper or (mode in (2, 4) and 79 <= damper <= 200)
        assert not bump or (mode in (3, 4) and bump == 333)
        if spring or damper or bump:
            assert rolling and frame[20] in b"12345678" and not (frame[77] & 3)
            assert struct.unpack_from("<H", frame, 24)[0] >= 288
            effects += 1
        peak = max(peak, spring, damper, bump)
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
