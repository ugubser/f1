#!/bin/sh
set -eu
if [ "$#" -ne 0 ]; then echo 'This shortcut takes no arguments.' >&2; exit 2; fi
exec sh "$(dirname "$0")/Drive with SF1000 USB.command" --feedback-menu
