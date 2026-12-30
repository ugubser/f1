#!/bin/sh
# Prefer wheel input. The separate USB shortcut also selects the dashboard.
set -eu
cd "$(dirname "$0")"
exec sh "./Drive Monza.command" --monaco --wheel "$@"
