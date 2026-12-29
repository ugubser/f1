#!/bin/sh
# Standalone hardware experiment. Neither Drive nor the build script runs it.
set -eu
case "$#:${1:-}" in
    0:|1:--probe) ;;
    *) echo 'Open Check TS-XW kerb.command in Terminal, or use --probe for a read-only check.' >&2; exit 2 ;;
esac
cd "$(dirname "$0")/.."
mkdir -p build
xcrun clang -std=gnu11 -Wall -Wextra -Wno-deprecated-declarations \
    sf1000/native/bench_macos.m sf1000/native/tsxw_effects.c -o build/tsxw-kerb \
    -framework AppKit -framework CoreFoundation -framework IOKit
exec ./build/tsxw-kerb "$@"
