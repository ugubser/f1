#!/bin/sh
# Run from godot/ for a checkout or an exported Apple silicon build.
set -eu
exec xcrun clang -std=gnu11 -Wall -Wextra -Wno-deprecated-declarations \
    sf1000/native/macos.m sf1000/native/telemetry.c -o "$1" \
    -framework AppKit -framework CoreFoundation -framework IOKit -framework ForceFeedback
