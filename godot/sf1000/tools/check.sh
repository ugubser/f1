#!/bin/sh
# Offline check. No traffic to hardware, user profile or historical service.
set -eu
umask 077
cd "$(dirname "$0")/.."
base=$(pwd -P)
. "$base/tools/profile.sh"
find_drive
create_drive_profile
use_drive_shader_cache "$work/test-cache"
unset DRIVE_DISPLAY DRIVE_DISPLAY_REQUESTED
export HOME="$work" DRIVE_CHECK_LOG="$work/test.log"
"$engine" --headless --log-file "$work/godot.log" --main-pack "$pack" \
    --script "$base/tools/check.gd" --quit-after 180 -- --drive monaco --wheel
if [ ! -s "$work/test-cache/probe.bin" ] || ! grep -q "All checks passed" "$work/test.log" || grep -q "ERROR:" "$work/godot.log"; then
    echo 'Diagnostic check failed.' >&2
    exit 1
fi
