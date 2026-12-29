#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p build
xcrun clang -std=gnu11 -Wall -Wextra -Wno-deprecated-declarations \
    sf1000/native/macos.m sf1000/native/telemetry.c -o build/sf1000 \
    -framework AppKit -framework CoreFoundation -framework IOKit -framework ForceFeedback
xcrun clang -std=gnu11 -Wall -Wextra -Wno-deprecated-declarations \
    sf1000/native/bench_macos.m sf1000/native/tsxw_effects.c -o build/tsxw-steering \
    -framework AppKit -framework CoreFoundation -framework IOKit
