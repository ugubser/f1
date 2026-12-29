#!/bin/sh
# Open the paused test sheet. A fresh physical hold is still required.
set -eu
case "$#:${1:-}" in
    0:) exec sh "$(dirname "$0")/Drive with SF1000 USB.command" --steering-check ;;
    1:--probe) ;;
    1:--terminal) shift ;;
    *) echo 'Usage: Check TS-XW steering.command [--probe | --terminal]' >&2; exit 2 ;;
esac
cd "$(dirname "$0")/.."
mkdir -p build
xcrun clang -std=gnu11 -Wall -Wextra -Wno-deprecated-declarations \
    sf1000/native/bench_macos.m sf1000/native/tsxw_effects.c -o build/tsxw-steering \
    -framework AppKit -framework CoreFoundation -framework IOKit
exec ./build/tsxw-steering --steering "$@"
