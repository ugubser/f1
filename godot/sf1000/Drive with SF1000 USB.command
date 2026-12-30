#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
case "$#:${1:-}" in
    0:|1:--probe|1:--demo|1:--feedback-menu|1:--ffb|1:--steering-check) ;;
    *) echo 'Usage: Drive with SF1000 USB.command [--probe | --demo | --feedback-menu | --ffb | --steering-check]' >&2; exit 2 ;;
esac
sh "sf1000/Build USB.command"
case "${1:-}" in
    --probe|--demo) exec ./build/sf1000 "$1" ;;
    --ffb) ./build/sf1000 --probe-force ;;
    # Godot prepares a B691 before opening the display. A display-only
    # preflight here would prevent the game ever reaching that step.
    *) ;;
esac
base="$PWD/sf1000"
. "$base/tools/profile.sh"
find_drive_engine "$PWD/build/TS-XW/tools"
export SDL_JOYSTICK_IOKIT=1 SDL_JOYSTICK_MFI=0 SDL_JOYSTICK_HIDAPI=0
if [ ! -d .godot/imported ]; then
    "$engine" --headless --editor --path . --import
fi
if [ "${1:-}" = "--ffb" ]; then
    echo "Enables low-strength steering spring and damping while driving."
    echo "Secure the base. Keep the rim clear and be ready to pause. Press Return to continue."
    read -r answer
fi
exec "$engine" --path . --script res://sf1000/tools/live.gd -- --drive monaco --wheel "$@"
