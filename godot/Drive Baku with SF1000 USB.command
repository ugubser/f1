#!/bin/sh
# The base may calibrate on startup. Keep clear of the wheel.
set -eu
cd "$(dirname "$0")"
exec sh "./Drive Baku.command" --wheel --sf1000-usb "$@"
