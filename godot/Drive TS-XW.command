#!/bin/sh
# Select the wheel for this launch. Never send commands to the base.
set -eu
cd "$(dirname "$0")"
exec sh "./Drive Monza.command" --monaco --wheel "$@"
