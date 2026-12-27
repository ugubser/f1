#!/bin/sh
# Explicitly request the paired dashboard alongside the normal Drive profile.
set -eu
cd "$(dirname "$0")"
exec sh "./Drive TS-XW.command" --sf1000 "$@"
