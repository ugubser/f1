#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p build
sh "sf1000/tools/build_display.sh" build/sf1000
xcrun clang -std=gnu11 -Wall -Wextra -Wno-deprecated-declarations \
    sf1000/native/bench_macos.m sf1000/native/tsxw_effects.c -o build/tsxw-steering \
    -framework AppKit -framework CoreFoundation -framework IOKit
