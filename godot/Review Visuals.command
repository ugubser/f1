#!/bin/sh
# Offline G51b. No server, joystick or saved camera calibration required.
set -eu
cd "$(dirname "$0")"
if [ -f "./Run Monaco.command" ]; then
    exec sh "./Run Monaco.command" "$@" -- --visual-study
fi
app="./F1 Replay - Monaco.app/Contents/MacOS/F1 Replay - Monaco"
if [ -x "$app" ]; then
    exec "$app" "$@" -- --visual-study
fi
echo 'Keep this launcher next to the F1 Replay app or in the godot checkout.' >&2
exit 1
