#!/usr/bin/env bash
# Checks that every package in profile/packages.x86_64 exists in Arch's
# official repos (core, extra, multilib). AUR packages that build.sh builds
# itself are skipped. Runs inside an archlinux container (see the CI workflow).
set -uo pipefail
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1
grep -q '^\[multilib\]' /etc/pacman.conf || printf '\n[multilib]\nInclude = /etc/pacman.d/mirrorlist\n' >> /etc/pacman.conf
pacman -Sy --noconfirm >/dev/null
AUR=$(grep -oP 'for pkg in \K[^;]+' build.sh)
missing=0
while read -r p; do
    p="${p%%#*}"; p="${p//[[:space:]]/}"
    [ -z "$p" ] && continue
    case " $AUR " in *" $p "*) continue;; esac
    if ! pacman -Si "$p" >/dev/null 2>&1 && ! pacman -Sg "$p" >/dev/null 2>&1; then
        echo "NOT IN ARCH REPOS: $p"; missing=$((missing+1))
    fi
done < profile/packages.x86_64
echo "$missing missing package(s)"
[ "$missing" -eq 0 ]
