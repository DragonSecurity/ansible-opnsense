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

# PyYAML ships with ansible-core; use the interpreter ansible runs on.
PY="${PYTHON:-$(head -1 "$(command -v ansible)" | sed 's/^#!//')}"
exec "$PY" "$HERE/tools/generate.py" \
  --source "$CACHE/core-$VERSION" \
  --source "$CACHE/plugins-$VERSION" \
  --version "$VERSION"
