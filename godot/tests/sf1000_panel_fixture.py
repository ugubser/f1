#!/usr/bin/env python3
"""Inert test double for Drive's child pipe. No device API or hardware access."""
import os
import select
import sys
import time

assert sys.argv[1:] == ["--drive", str(os.getppid())]
effect = None
level = 0
started = time.monotonic()
while time.monotonic() - started < 3:
    assert select.select([0], [], [], 1)[0]
    data = os.read(0, 32)
    if not data:
        sys.exit(0)
    if b"X" in data:
        if os.environ.get("F1_TEST_STALLED_STOP"):
            time.sleep(1.0)
        ms, stops = (2435, 2) if level else (0, 0)
        print(f"end cancelled 32768 {level} {ms} {stops}", flush=True)
        sys.exit(0)
    if effect is None:
        effect = data[:1]
        assert effect in [b"S", b"D"]
        print("test tap 32768 0 0 0", flush=True)
    assert data == effect * len(data)
    if time.monotonic() - started > 0.2:
        level = 800 if effect == b"S" else 200
        print(f"test active 36864 {level} 2435 0", flush=True)
        if effect == b"D" and time.monotonic() - started > 0.6:
            # Exercise a final status split between successive reads.
            print("end released ", end="", flush=True)
            time.sleep(0.035)
            print("32800 200 2790 2", flush=True)
            sys.exit(0)
sys.exit(1)
