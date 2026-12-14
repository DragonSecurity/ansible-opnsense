#!/usr/bin/env bash
# Regenerate every GENERATED module from the OPNsense source of one release.
#
#   tools/regenerate.sh 26.7.11
#
# Fetches opnsense/core and opnsense/plugins at that tag into .scratch/upstream
# (git-ignored, reused when already present) and runs tools/generate.py over both.
set -euo pipefail

VERSION="${1:?usage: tools/regenerate.sh <opnsense-version, e.g. 26.7.11>}"
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
CACHE="$HERE/.scratch/upstream"
mkdir -p "$CACHE"
[ -f "$HERE/.scratch/.gitignore" ] || printf '*\n' > "$HERE/.scratch/.gitignore"

fetch() {  # repo dest
  if [ -d "$2/.git" ]; then
    echo "==> using $2" >&2
  else
    echo "==> fetching $1 $VERSION" >&2
    git -c advice.detachedHead=false clone -q --depth 1 --branch "$VERSION" \
      "https://github.com/opnsense/$1.git" "$2"
  fi
}

fetch core "$CACHE/core-$VERSION"
fetch plugins "$CACHE/plugins-$VERSION"

# The generator's own environment (defusedxml, PyYAML), kept out of the
# interpreter Ansible runs on. Rebuilt when tools/requirements.txt changes.
VENV="$HERE/.scratch/venv"
STAMP="$VENV/.requirements"
if ! cmp -s "$HERE/tools/requirements.txt" "$STAMP" 2>/dev/null; then
  echo "==> preparing generator venv" >&2
  rm -rf "$VENV"
  "${PYTHON:-python3}" -m venv "$VENV"
  "$VENV/bin/python" -m pip install -q --disable-pip-version-check -r "$HERE/tools/requirements.txt"
  cp "$HERE/tools/requirements.txt" "$STAMP"
fi

exec "$VENV/bin/python" "$HERE/tools/generate.py" \
  --source "$CACHE/core-$VERSION" \
  --source "$CACHE/plugins-$VERSION" \
  --version "$VERSION"
