#!/bin/sh
# Launching this shortcut opts into unicast output to the paired wheel.
set -eu
cd "$(dirname "$0")"
if [ -z "${DRIVE_PACK:-}" ] && [ -f "../Drive with SF1000.command" ]; then
    exec /bin/sh "../Drive with SF1000.command" "$@"
fi
exec /bin/sh "./Trace Drive.command" --sf1000 "$@"
