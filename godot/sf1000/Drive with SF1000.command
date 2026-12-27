#!/bin/sh
# Launching this shortcut opts into unicast output to the paired wheel.
set -eu
cd "$(dirname "$0")"
exec /bin/sh "./Trace Drive.command" --sf1000 "$@"
