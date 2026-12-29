#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh "sf1000/Build USB.command"
./build/sf1000 --probe
if [ "${1:-}" = "--probe" ]; then exit 0; fi
GODOT="${GODOT:-/Applications/Godot.app/Contents/MacOS/Godot}"
if [ ! -x "$GODOT" ]; then
    echo "Set GODOT to the path of your Godot 4.8 executable." >&2
    exit 1
fi
export SDL_JOYSTICK_IOKIT=1 SDL_JOYSTICK_MFI=0 SDL_JOYSTICK_HIDAPI=0
if [ ! -d .godot/imported ]; then
    "$GODOT" --headless --path . --import
fi
if [ "${1:-}" = "--ffb" ]; then
    echo "Enables low-strength steering spring and damping while driving."
    echo "Secure the base. Keep the rim clear and be ready to pause. Press Return to continue."
    read -r answer
    set -- --ffb
else
    set --
fi
exec "$GODOT" --path . --script res://sf1000/tools/live.gd -- --drive monaco --wheel "$@"
