#!/bin/sh
# Read-only controller check. Run with a real window to initialise SDL.
set -eu
cd "$(dirname "$0")"
app="./Wheel Tools/Wheel Check.app/Contents/MacOS/Wheel Check"
mode=iokit
if [ "${1:-}" = "--standard" ]; then
    mode=standard
fi
check_wheel() (
    if [ "$mode" = iokit ] && [ "$(uname -s)" = Darwin ]; then
        export SDL_JOYSTICK_IOKIT=1 SDL_JOYSTICK_MFI=0 SDL_JOYSTICK_HIDAPI=0
    fi
    set -- --audio-driver Dummy --windowed --resolution 1080x680
    if [ -f "./Run Monaco.command" ]; then
        set -- "$@" --scene res://tools/check_wheel.tscn
    fi
    set -- "$@" -- "--$mode"
    if [ -f "./Drive TS-XW.command" ] && [ -f "./Drive Monza.command" ]; then
        set -- "$@" --can-drive
    fi
    if [ -f "./Run Monaco.command" ]; then
        exec sh "./Run Monaco.command" "$@"
    elif [ -x "$app" ]; then
        exec "$app" "$@"
    fi
    echo 'Keep Check Wheel.command next to the Wheel Tools folder.' >&2
    exit 1
)
while :; do
    status=0
    check_wheel || status=$?
    case "$status" in
        29)
            if [ "$mode" = iokit ]; then mode=standard; else mode=iokit; fi
            ;;
        30)
            if [ "$mode" = standard ]; then
                exec sh "./Drive TS-XW.command" --standard
            fi
            exec sh "./Drive TS-XW.command"
            ;;
        *) exit "$status" ;;
    esac
done
