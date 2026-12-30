#!/bin/sh
# Optional user-initiated startup. Never called by Drive or Check Wheel.
set -u
cd "$(dirname "$0")" || exit 1
helper="./Wheel Tools/tsxw-start"
if [ ! -x "$helper" ]; then
    helper="./build/tsxw-start"
fi
if [ ! -x "$helper" ]; then
    helper="./tools/tsxw/target/release/tsxw-start"
fi
if [ "$(uname -s)" != "Darwin" ] || [ ! -x "$helper" ]; then
    echo 'Use the Apple silicon download with the Wheel Tools folder beside this file.' >&2
    exit 1
fi
"$helper"
status=$?
if [ -t 0 ]; then
    printf '\nPress Return to close. '
    read -r ignored
fi
exit "$status"
