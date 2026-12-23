#!/bin/sh
# MakinTamvan one-liner bootstrap (POSIX sh, works on Alpine/busybox).
#
# Install / update (same command every time; re-downloads the latest):
#   curl -fsSL https://raw.githubusercontent.com/saputrodwi/MakinTamvan-Skill/main/install.sh | sh
#
# Into one project instead of global:
#   curl -fsSL https://raw.githubusercontent.com/saputrodwi/MakinTamvan-Skill/main/install.sh | sh -s -- --project /path/to/your/app
#
# Other options: --uninstall, --dry-run (pass after 'sh -s --').
#
# It downloads the current main branch into a temp dir (git shallow clone,
# or the GitHub tarball when git is missing), runs install.py from there,
# and cleans the temp dir up. Nothing is kept on disk.
set -eu

RAW="https://raw.githubusercontent.com/saputrodwi/MakinTamvan-Skill/main"
SRC=""
DIR=""

if command -v git >/dev/null 2>&1; then
    DIR=$(mktemp -d)
    trap 'rm -rf "$DIR"' EXIT INT
    echo "makintamvan: downloading latest (git shallow clone)..."
    git clone --depth 1 --quiet "https://github.com/saputrodwi/MakinTamvan-Skill.git" "$DIR/repo"
    SRC="$DIR/repo"
elif command -v curl >/dev/null 2>&1 && command -v tar >/dev/null 2>&1; then
    DIR=$(mktemp -d)
    trap 'rm -rf "$DIR"' EXIT INT
    echo "makintamvan: downloading latest (tarball)..."
    curl -fsSL "https://github.com/saputrodwi/MakinTamvan-Skill/archive/refs/heads/main.tar.gz" -o "$DIR/mtv.tgz"
    tar -xzf "$DIR/mtv.tgz" -C "$DIR"
    SRC="$DIR/MakinTamvan-Skill-main"
else
    echo "error: need git, or curl + tar, to download the skill" >&2
    exit 2
fi

command -v python3 >/dev/null 2>&1 || { echo "error: python3 is required" >&2; exit 2; }

exec python3 "$SRC/install.py" "$@"
