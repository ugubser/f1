#!/bin/sh
# Use the same process-local joystick setup as Drive Monza.
set -eu
cd "$(dirname "$0")"
exec sh "./Drive Monza.command" --monaco "$@"
