#!/bin/sh
# Open Drive from a checkout or alongside the exported app. Start offline.
set -eu
cd "$(dirname "$0")"
circuit=monza
case "${1:-}" in
    --monaco|--singapore|--vegas) circuit=${1#--}; shift ;;
esac
wheel=false
if [ "${1:-}" = "--wheel" ]; then
    wheel=true
    shift
fi
dashboard=false
if [ "${1:-}" = "--sf1000" ]; then
    dashboard=true
    shift
fi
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
if [ "$dashboard" = true ]; then
    set -- "$@" --sf1000
fi
if [ -f "./Run Monaco.command" ]; then
    exec sh "./Run Monaco.command" "$@"
fi
app="./F1 Replay - Monaco.app/Contents/MacOS/F1 Replay - Monaco"
if [ -x "$app" ]; then
    exec "$app" "$@"
fi
echo 'Keep this launcher next to the F1 Replay app or in the godot checkout.' >&2
exit 1
