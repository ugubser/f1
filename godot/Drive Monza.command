#!/bin/sh
# Open Drive from a checkout or alongside the exported app. Start offline.
set -eu
cd "$(dirname "$0")"
circuit=monza
case "${1:-}" in
    --circuit)
        case "${2:-}" in
            ''|*[!a-z0-9]*) echo 'Choose a circuit shortcut from the Drive folder.' >&2; exit 2 ;;
        esac
        circuit=$2
        shift 2
        ;;
    # Previous shortcuts and the original TS-XW launcher.
    --monaco|--singapore|--vegas|--baku|--miami) circuit=${1#--}; shift ;;
esac
wheel=false
if [ "${1:-}" = "--wheel" ]; then
    wheel=true
    shift
fi
dashboard=
case "${1:-}" in
    --sf1000|--sf1000-usb) dashboard=$1; shift ;;
esac
if [ "${1:-}" = "--standard" ]; then
    shift
elif [ "$(uname -s)" = "Darwin" ]; then
    # These SDL settings are scoped to this launch of Godot. They let the
    # Mac use unmapped USB devices such as the T.A320 Copilot.
    export SDL_JOYSTICK_IOKIT=1 SDL_JOYSTICK_MFI=0 SDL_JOYSTICK_HIDAPI=0
fi
set -- "$@" -- --drive "$circuit"
if [ "$wheel" = true ]; then
    set -- "$@" --wheel
fi
if [ -n "$dashboard" ]; then
    set -- "$@" "$dashboard"
fi
if [ -f "./Run Monaco.command" ]; then
    if [ "$dashboard" = "--sf1000-usb" ]; then
        mkdir -p build
        sh "sf1000/tools/build_display.sh" build/sf1000
    fi
    exec sh "./Run Monaco.command" "$@"
fi
app="./F1 Replay - Monaco.app/Contents/MacOS/F1 Replay - Monaco"
if [ -x "$app" ]; then
    exec "$app" "$@"
fi
echo 'Keep this launcher next to the F1 Replay app or in the godot checkout.' >&2
exit 1
