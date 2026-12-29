# The USB checkout can also use an editor from a local TS-XW companion.
find_drive_engine() {
    engine=${GODOT:-}
    if [ -z "$engine" ]; then
        for dir in "$base/tools" /Applications "$HOME/Applications" "$@"; do
            if [ -x "$dir/Godot.app/Contents/MacOS/Godot" ]; then
                engine="$dir/Godot.app/Contents/MacOS/Godot"
                break
            fi
        done
    fi
    if [ -z "$engine" ]; then engine=$(command -v godot || true); fi
    if [ ! -x "$engine" ]; then
        echo "Install standard Godot 4.8 in Applications or set GODOT to the executable." >&2
        exit 1
    fi
}

# Resolve the engine and game pack before switching HOME. A standalone
# copy of this folder can travel with an extracted macOS download.
find_drive() {
    resource="F1 Replay - Monaco.app/Contents/Resources/F1 Replay - Monaco.pck"
    pack=${DRIVE_PACK:-"$HOME/Downloads/F1-Drive-0.48.0-macOS/$resource"}
    if [ -z "${DRIVE_PACK:-}" ] && [ -f "$base/../$resource" ]; then
        pack="$base/../$resource"
    fi
    if [ ! -f "$pack" ] || [ ! -r "$pack" ]; then
        echo "Keep the extracted Drive 0.48.0 game in Downloads or set DRIVE_PACK to its .pck file." >&2
        exit 1
    fi
    find_drive_engine
}

# Source from the launcher and offline checks. The caller supplies umask 077.
# Godot 4.8 can fail to open user:// if HOME contains duplicate separators.
# macOS normally gives TMPDIR a trailing slash. Use a canonical parent.
create_drive_profile() {
    parent=$(CDPATH= cd "${TMPDIR:-/tmp}" && pwd -P)
    work=$(mktemp -d "${parent%/}/drive-check.XXXXXXXX")
    trap 'rm -rf "$work"' EXIT
    data="Library/Application Support/Godot/app_userdata/F1 Replay - Monaco"
    mkdir -p "$work/$data"
}

# Only the generated shaders can outlive the temporary settings. Deleting
# the profile removes the link, leaving the launcher's private cache intact.
use_drive_shader_cache() {
    if ! mkdir -p "$1" || ! ln -s "$1" "$work/$data/shader_cache"; then
        echo "Shared shader cache unavailable. Using this run's temporary cache." >&2
    fi
    if [ -d "$base/Cache" ]; then touch "$base/Cache/.gdignore" || :; fi
}
