#!/bin/sh
# Use the saved wheel calibration and request the paired dashboard at Baku.
set -eu
cd "$(dirname "$0")"
exec sh "./Drive Baku.command" --wheel --sf1000 "$@"
