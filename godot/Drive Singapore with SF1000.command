#!/bin/sh
# Use the saved wheel calibration and request the paired dashboard at Marina Bay.
set -eu
cd "$(dirname "$0")"
exec sh "./Drive Singapore.command" --wheel --sf1000 "$@"
