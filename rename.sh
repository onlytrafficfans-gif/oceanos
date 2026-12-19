#!/usr/bin/env bash
# Renames the distro everywhere.   Usage:  ./rename.sh "Orbit"
# (Use one word. Run it once, before building.)
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
NEW="${1:?Usage: ./rename.sh NewName}"
[[ "$NEW" =~ ^[A-Za-z][A-Za-z0-9]*$ ]] || { echo "Use a single word (letters/numbers)"; exit 1; }
lower="${NEW,,}"; upper="${NEW^^}"
# 1) text inside files
grep -rlIZ -e Nova -e nova -e NOVA profile build.sh README.md 2>/dev/null \
  | xargs -0 sed -i "s/Nova/${NEW}/g; s/nova/${lower}/g; s/NOVA/${upper}/g"
# 2) file and folder names (deepest first)
find profile -depth -name '*[Nn]ova*' | while read -r p; do
    d="$(dirname "$p")"; b="$(basename "$p")"
    b="${b//Nova/$NEW}"; b="${b//nova/$lower}"
    mv "$p" "$d/$b"
done
echo "Renamed to $NEW. Build with ./docker-build.sh"
