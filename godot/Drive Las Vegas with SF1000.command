#!/bin/sh
# Use the saved wheel calibration and request the paired dashboard at the Strip.
set -eu
cd "$(dirname "$0")"
exec sh "./Drive Las Vegas.command" --wheel --sf1000 "$@"
