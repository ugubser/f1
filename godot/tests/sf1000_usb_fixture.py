#!/usr/bin/env python3
"""Inert display child. Collect complete samples without opening a device."""
import os
import sys

assert sys.argv[1:] == ["--live"]
with open(os.environ["SF1000_TEST_RECORDS"], "ab", buffering=0) as records:
    while data := sys.stdin.buffer.read(80):
        assert len(data) == 80 and data[:4] == b"DRV2"
        records.write(data)
        if os.getenv("SF1000_TEST_UNPLUG"):
            sys.exit(1)
