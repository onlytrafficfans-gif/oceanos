#!/usr/bin/env bash
# Checks that every Flathub app id Ocean uses (Ocean Get catalog, first-boot
# installer) really exists on Flathub. Runs inside an archlinux container in CI.
set -uo pipefail
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1
pacman -Sy --noconfirm --needed flatpak python >/dev/null
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
ids=$(python3 -c '
import json,re
a=json.load(open("profile/airootfs/usr/share/ocean/get/apps.json"))["apps"]
ids={v["flatpak"] for v in a.values() if v.get("flatpak")}
ids|=set(re.findall(r"\b(?:com|org|io|us|no|fr|fm|studio)\.[\w.-]+\.[\w-]+\b",open("profile/airootfs/usr/lib/ocean/ocean-preinstall-apps").read()))
print("\n".join(sorted(ids)))')
missing=0
for id in $ids; do
    if flatpak remote-info --user flathub "$id" >/dev/null 2>&1; then echo "ok   $id"
    else echo "NOT ON FLATHUB: $id"; missing=$((missing+1)); fi
done
echo "$missing missing Flathub app(s)"
[ "$missing" -eq 0 ]
