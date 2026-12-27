#!/bin/sh
# Same process-local input and display options as the other Drive launchers.
set -eu
cd "$(dirname "$0")"
exec sh "./Drive Monza.command" --singapore "$@"
