#!/bin/sh
# Modern Drive includes the pause history. Keep the isolated 0.48.0
# observer available for a standalone copy or an explicit old game pack.
set -eu
umask 077
cd "$(dirname "$0")"
if [ -z "${DRIVE_PACK:-}" ] && [ -f "../Drive with SF1000.command" ]; then
    exec /bin/sh "../Drive TS-XW.command" "$@"
fi
base=$(pwd -P)
. "$base/tools/profile.sh"
find_drive

unset DRIVE_DISPLAY DRIVE_DISPLAY_REQUESTED
if [ "${1:-}" = --sf1000 ]; then
    shift
    export DRIVE_DISPLAY_REQUESTED=1
    . "$base/tools/pairing.sh"
    if match_wheel "$base/tools/wheel.local"; then
        export DRIVE_DISPLAY="$ip"
        printf '%s\n' "SF1000 matched. Telemetry goes only to the paired wheel while driving." \
            "If macOS asks, allow Local Network access to send telemetry."
    else
        printf '%s\n' "Could not verify the SF1000. Display output is off for this run." \
            "Check Wi-Fi and tools/wheel.local. Pause diagnostics will still work."
    fi
fi

# Match Drive TS-XW.command. Never send commands to the base.
if [ "${1:-}" != --standard ]; then
    export SDL_JOYSTICK_IOKIT=1 SDL_JOYSTICK_MFI=0 SDL_JOYSTICK_HIDAPI=0
fi
create_drive_profile
use_drive_shader_cache "$base/Cache/0.48.0/shader_cache"
if [ -r "$HOME/$data/viewer-drive.cfg" ]; then
    cp "$HOME/$data/viewer-drive.cfg" "$work/$data/viewer-drive.cfg"
fi
export HOME="$work"
export DRIVE_CHECK_LOG="$base/Drive pauses.log"
printf '%s\n' "Drive 0.48.0   /   Pause diagnostic" \
    "Using a temporary copy of your wheel settings. New settings and lap records expire on exit." \
    "Leave this Terminal window open. The pause history stays beside the launcher."
"$engine" --main-pack "$pack" --script "$base/tools/observe.gd" \
    --log-file "$work/engine.log" -- --drive monaco --wheel
