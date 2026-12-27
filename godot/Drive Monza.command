#!/bin/sh
# Open Drive from a checkout or alongside the exported app. Start offline.
set -eu
cd "$(dirname "$0")"
circuit=monza
if [ "${1:-}" = "--monaco" ]; then
    circuit=monaco
    shift
fi
if [ "${1:-}" = "--standard" ]; then
    shift
elif [ "$(uname -s)" = "Darwin" ]; then
    # These SDL settings are scoped to this launch of Godot. They let the
    # Mac Studio use the unlisted Thrustmaster T.A320 Copilot as a joystick.
    export SDL_JOYSTICK_IOKIT=1 SDL_JOYSTICK_MFI=0 SDL_JOYSTICK_HIDAPI=0
fi
if [ -f "./Run Monaco.command" ]; then
    exec sh "./Run Monaco.command" "$@" -- --drive "$circuit"
fi
app="./F1 Replay - Monaco.app/Contents/MacOS/F1 Replay - Monaco"
if [ -x "$app" ]; then
    exec "$app" "$@" -- --drive "$circuit"
fi
echo 'Keep this launcher next to the F1 Replay app or in the godot checkout.' >&2
exit 1
