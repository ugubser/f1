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
life = temperature = -1
terminal = False
profile = None
with open(os.environ["SF1000_RACE_RECORDS"], "ab", buffering=0) as records:
    while True:
        if scenario == "recover" and count == 1:
            activity = 4
        print(f"q {count+1} {peak} {effects} {activity}", flush=True)
        first = sys.stdin.buffer.read(1)
        if not first or first == b"X":
            break
        frame = first + sys.stdin.buffer.read(95)
        kind, seq, spring, damper, bump, effect, flags = struct.unpack_from("<4sIHHHBB", frame)
        assert kind == b"RAC4" and seq == count + 1 and effect == mode
        rolling, impact, crash = flags & 1, flags & 2, flags & 4
        if scenario == "recover" and seq == 2:
            assert rolling and not (bump or impact or crash)
        assert profile is None or profile == flags & 0xf8
        profile = flags & 0xf8
        firm = flags & 8
        kerb_strength, hit_strength = (flags >> 4) & 3, flags >> 6
        assert not kerb_strength or (firm and mode in (3, 4) and kerb_strength <= 2)
        assert not hit_strength or (firm and mode in (4, 5) and hit_strength <= 2)
        assert frame[16:20] == b"DRV2" and len(frame) == 96
        assert not spring or (mode in (1, 4) and 333 <= spring <= 800)
        assert not damper or (mode in (2, 4) and 79 <= damper <= 200)
        if impact:
            assert count and mode in (4, 5) and bump in ((650, 733, 800) if firm else (500, 650, 800))
        else:
            assert not bump or (mode in (3, 4) and bump == (733 if firm else 333))
        assert not crash or (impact and bump == 800 and not rolling)
        if spring or damper or bump:
            assert not (frame[77] & 3) and frame[22] != 2
            if spring or damper or not impact:
                assert rolling and frame[20] in b"12345678"
                assert struct.unpack_from("<H", frame, 24)[0] >= 288
            effects += 1
            starts[0] += bool(spring)
            starts[1] += bool(damper)
            starts[2] += bool(bump and not impact)
            starts[3] += bool(impact)
        activity = 3 if impact else 2 if bump else int(bool(spring or damper))
        strength = hit_strength if impact else kerb_strength
        peak = max(peak, spring, damper, (bump * (2 + strength) + 1) // 2)
        if frame[76]:
            life = 10000 - struct.unpack_from("<H", frame, 78)[0]
            temperature = struct.unpack_from("<i", frame, 80)[0]
        count += 1
        records.write(frame)
        if terminal:
            assert not spring and not damper and not bump and flags == profile
            break
        terminal = bool(crash)
        if scenario == "lost":
            sys.exit(1)
        if scenario == "slow":
            time.sleep(2)
            sys.exit(1)
        if scenario == "late":
            print("end", "timeout", peak, effects, count, *starts, 0, 1, 0, life, temperature, flush=True)
            sys.exit(1)
        time.sleep(.016)
reason = "unsafe" if scenario == "unsafe" else "stopped"
print("end", reason, peak, effects, count, *starts, sum(starts[2:]),
      0, 0, life, temperature, int(scenario == "recover"), 2 if scenario == "recover" else 0, flush=True)
