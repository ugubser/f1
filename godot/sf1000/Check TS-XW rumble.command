#!/bin/sh
# Standalone Mac test. The terminal helper waits for a fresh Return per burst.
set -eu
case "$#:${1:-}" in
    0:|1:--probe) ;;
    *) echo 'Open Check TS-XW rumble.command locally or use --probe.' >&2; exit 2 ;;
esac
cd "$(dirname "$0")/.."
mkdir -p build
xcrun clang -std=gnu11 -Wall -Wextra -Wno-deprecated-declarations \
    sf1000/native/bench_macos.m sf1000/native/tsxw_effects.c -o build/tsxw-rumble \
    -framework AppKit -framework CoreFoundation -framework IOKit
exec ./build/tsxw-rumble --rumble "$@"
