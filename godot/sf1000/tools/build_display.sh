#!/bin/sh
# Keep the racing helper separate. The regular display executable
# never links the direct motor encoder. Both helpers share telemetry.c.
set -eu
# Finder's checkout launchers need the same startup helper as the archive.
# package_mac.py builds its own copy with the third-party notices.
if [ "$1" = build/sf1000 ] && [ -f tools/tsxw/Cargo.toml ]; then
    PATH="$PATH:$HOME/.cargo/bin:/opt/homebrew/bin:/usr/local/bin"
    export PATH
    if ! command -v cargo >/dev/null && command -v rustup >/dev/null; then
        compiler=$(rustup which rustc 2>/dev/null || true)
        if [ -n "$compiler" ]; then PATH="$(dirname "$compiler"):$PATH"; fi
    fi
    if command -v cargo >/dev/null && command -v rustc >/dev/null; then
        DYLD_FALLBACK_LIBRARY_PATH="$(rustc --print sysroot)/lib" \
            cargo build --manifest-path tools/tsxw/Cargo.toml --locked --release --target-dir build/tsxw
        install -m 755 build/tsxw/release/tsxw-start build/tsxw-start
    elif [ ! -x build/tsxw-start ]; then
        echo 'Install Rust for automatic TS-XW startup or use the packaged Mac game.' >&2
    fi
fi
xcrun clang -std=gnu11 -Wall -Wextra -Wno-deprecated-declarations \
    sf1000/native/macos.m sf1000/native/telemetry.c -o "$1" \
    -framework AppKit -framework CoreFoundation -framework IOKit -framework ForceFeedback
exec xcrun clang -std=gnu11 -Wall -Wextra -Wno-deprecated-declarations \
    sf1000/native/race_macos.m sf1000/native/telemetry.c sf1000/native/tsxw_effects.c \
    -o "$(dirname "$1")/tsxw-race" -framework AppKit -framework CoreFoundation -framework IOKit
