#!/bin/sh
# Drive starts paused, prepares the base if needed and uses USB for the
# SF1000 display and in-race feedback. Keep clear during calibration.
set -eu
cd "$(dirname "$0")"
exec sh "./Drive TS-XW.command" --sf1000-usb "$@"
