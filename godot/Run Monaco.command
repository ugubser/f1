#!/bin/sh
# Run the checked-out project on macOS without opening the editor.
set -eu
cd "$(dirname "$0")"
if [ -z "${GODOT:-}" ]; then
    for candidate in /Applications/Godot.app/Contents/MacOS/Godot "$HOME/Applications/Godot.app/Contents/MacOS/Godot" \
        "$PWD/build/TS-XW/tools/Godot.app/Contents/MacOS/Godot" "$PWD/sf1000/tools/Godot.app/Contents/MacOS/Godot"; do
        if [ -x "$candidate" ]; then
            GODOT=$candidate
            break
        fi
    done
fi
if [ -z "${GODOT:-}" ]; then
    GODOT=$(command -v godot || true)
fi
if [ -z "$GODOT" ]; then
    echo 'Install Godot 4.8 (standard) in Applications, then run this again.' >&2
    exit 1
fi
"$GODOT" --headless --editor --path . --import
exec "$GODOT" --path . "$@"
