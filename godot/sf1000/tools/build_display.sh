#!/bin/sh
# Keep the opt-in racing helper separate. The regular display executable
# never links the direct motor encoder. Both helpers share telemetry.c.
set -eu
xcrun clang -std=gnu11 -Wall -Wextra -Wno-deprecated-declarations \
    sf1000/native/macos.m sf1000/native/telemetry.c -o "$1" \
    -framework AppKit -framework CoreFoundation -framework IOKit -framework ForceFeedback
exec xcrun clang -std=gnu11 -Wall -Wextra -Wno-deprecated-declarations \
    sf1000/native/race_macos.m sf1000/native/telemetry.c sf1000/native/tsxw_effects.c \
    -o "$(dirname "$1")/tsxw-race" -framework AppKit -framework CoreFoundation -framework IOKit
