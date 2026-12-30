#!/usr/bin/env python3
"""No HID or device libraries. Exercise the actual two-way Godot pipe."""
import os
import struct
import sys
import time

assert sys.argv[1:3] == ["--drive", str(os.getppid())]
mode = ["spring", "damper", "kerb", "all", "collision"].index(sys.argv[3]) + 1
scenario = os.environ.get("SF1000_RACE_CASE", "ok")
peak = effects = count = activity = 0
starts = [0, 0, 0, 0]
terminal = False
firm = None
with open(os.environ["SF1000_RACE_RECORDS"], "ab", buffering=0) as records:
    while True:
        print(f"q {count+1} {peak} {effects} {activity}", flush=True)
        first = sys.stdin.buffer.read(1)
        if not first or first == b"X":
            break
        frame = first + sys.stdin.buffer.read(95)
        kind, seq, spring, damper, bump, effect, flags = struct.unpack_from("<4sIHHHBB", frame)
        assert kind == b"RAC3" and seq == count + 1 and effect == mode and flags < 16
        rolling, impact, crash = flags & 1, flags & 2, flags & 4
        assert firm is None or firm == flags & 8
        firm = flags & 8
        assert frame[16:20] == b"DRV2" and len(frame) == 96
        assert not spring or (mode in (1, 4) and 333 <= spring <= 800)
        assert not damper or (mode in (2, 4) and 79 <= damper <= 200)
        if impact:
            assert count and mode in (4, 5) and bump in (500, 650, 800)
        else:
            assert not bump or (mode in (3, 4) and bump == 333)
        assert not crash or (impact and bump == 800 and not rolling)
        if spring or damper or bump:
            assert not (frame[77] & 3) and frame[22] != 2
            if spring or damper or not impact:
                assert rolling and frame[20] in b"12345678"
                assert struct.unpack_from("<H", frame, 24)[0] >= 288
            effects += 1
            starts[0] += bool(spring)
            starts[1] += bool(damper)
            starts[2] += bump == 333
            starts[3] += bool(impact)
        activity = 3 if impact else 2 if bump else int(bool(spring or damper))
        peak = max(peak, spring, damper, bump)
        count += 1
        records.write(frame)
        if terminal:
            assert not spring and not damper and not bump and flags == firm
            break
        terminal = bool(crash)
        if scenario == "lost":
            sys.exit(1)
        if scenario == "slow":
            time.sleep(2)
            sys.exit(1)
        if scenario == "late":
            print("end", "timeout", peak, effects, count, *starts, flush=True)
            sys.exit(1)
        time.sleep(.016)
reason = "unsafe" if scenario == "unsafe" else "stopped"
print("end", reason, peak, effects, count, *starts, flush=True)
