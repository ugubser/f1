#!/bin/sh
# Start paused in Monaco. Only the display is requested. No base mode change.
set -eu
cd "$(dirname "$0")"
exec sh "./Drive TS-XW.command" --sf1000-usb "$@"
