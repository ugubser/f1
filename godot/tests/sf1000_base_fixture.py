#!/usr/bin/env python3
"""Simulate TS-XW startup over Drive's real subprocess pipes, without USB."""
import os
import sys
import time

assert sys.argv[1:] == ["--drive"]
case = os.environ.get("SF1000_BASE_CASE", "startup")
with open(os.environ["SF1000_BASE_RECORDS"], "a", buffering=1) as records:
    print("open", case, file=records)
    if case in ("startup", "repeat", "timeout"):
        print("startup", flush=True)
        if sys.stdin.readline() != "START\n":
            sys.exit(1)
        print("request", file=records)
        if case == "repeat":
            print("startup", flush=True)
            assert not sys.stdin.readline()
        elif case == "timeout":
            print("timeout", flush=True)
        else:
            time.sleep(.08)
            print("ready b692", flush=True)
    elif case == "silent":
        assert not sys.stdin.readline()
    else:
        print(case, flush=True)
