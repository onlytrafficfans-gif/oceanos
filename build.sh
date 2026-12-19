#!/usr/bin/env bash
# =============================================================================
#  Builds the Ocean OS ISO.  Must run as root ON ARCH LINUX (or inside the
#  Arch Docker container - see docker-build.sh, which is the easy way).
#  Result: out/ocean-os-YYYY.MM.DD-x86_64.iso
# =============================================================================
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
ROOT="$PWD"

[[ $EUID -eq 0 ]] || { echo "Please run as root (sudo ./build.sh)"; exit 1; }
command -v pacman >/dev/null || { echo "This needs Arch Linux. Use ./docker-build.sh instead."; exit 1; }

echo "==> 1/4  Installing build tools"
# multilib is needed on the build machine too (for the 32-bit graphics libs)
grep -q '^\[multilib\]' /etc/pacman.conf || printf '\n[multilib]\nInclude = /etc/pacman.d/mirrorlist\n' >> /etc/pacman.conf
pacman -Syu --noconfirm --needed archiso git base-devel sudo

echo "==> 2/4  Building the Calamares installer and the Brave browser from the AUR"
# Calamares and Brave are not in Arch's official repos, so we build them into a local repo.
# brave-bin repackages Brave's own official Linux build.
id ocean-builder &>/dev/null || useradd -m ocean-builder
echo "ocean-builder ALL=(ALL) NOPASSWD: /usr/bin/pacman" > /etc/sudoers.d/ocean-builder
mkdir -p "$ROOT/localrepo"
for pkg in ckbcomp calamares brave-bin; do
    if ls "$ROOT/localrepo/${pkg}-"*.pkg.tar.zst &>/dev/null; then
        echo "    $pkg already built, skipping"; continue
    fi
    rm -rf "/home/ocean-builder/$pkg"
    sudo -u ocean-builder git clone "https://aur.archlinux.org/${pkg}.git" "/home/ocean-builder/$pkg"
    ( cd "/home/ocean-builder/$pkg" && sudo -u ocean-builder makepkg -si --noconfirm --needed )
    cp /home/ocean-builder/$pkg/*.pkg.tar.zst "$ROOT/localrepo/"
done
repo-add -n "$ROOT/localrepo/ocean-local.db.tar.gz" "$ROOT"/localrepo/*.pkg.tar.zst

echo "==> 3/4  Preparing package settings"
cp profile/pacman.conf pacman.build.conf
cat >> pacman.build.conf <<CONF

[ocean-local]
SigLevel = Optional TrustAll
Server = file://$ROOT/localrepo
CONF

echo "==> 4/4  Building the ISO (this takes a while)"
# Free space first: the AUR build folders and the build tools' package cache.
rm -rf /home/ocean-builder/*/ 2>/dev/null || true
pacman -Scc --noconfirm >/dev/null || true
df -h "$ROOT" || true
rm -rf work
# Git does not keep empty folders: recreate the ones the profile needs.
mkdir -p profile/airootfs/root
mkarchiso -v -C pacman.build.conf -w work -o out profile
rm -rf work
echo
echo "Done! Your ISO is in: $ROOT/out/"
ls -lh out/
