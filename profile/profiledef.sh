#!/usr/bin/env bash
# shellcheck disable=SC2034
# ---------------------------------------------------------------------------
#  Ocean OS - archiso profile definition
#  Names live in this profile folder (no rename script).
# ---------------------------------------------------------------------------

iso_name="ocean-os"
iso_label="OCEAN_$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y%m)"
iso_publisher="Metallic V1"
iso_application="Ocean OS Live / Install"
iso_version="$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y.%m.%d)"
install_dir="arch"
buildmodes=('iso')
bootmodes=('bios.syslinux'
           'uefi.systemd-boot')
arch="x86_64"
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
# zstd = much faster to boot and build than xz, slightly bigger ISO
airootfs_image_tool_options=('-comp' 'zstd' '-Xcompression-level' '15' '-b' '1M')
# Boot splash (Plymouth) and a quiet boot on the live USB
kernel_params_x86_64="quiet splash zswap.enabled=0 lsm=landlock,lockdown,yama,integrity,apparmor,bpf"
file_permissions=(
  ["/etc/shadow"]="0:0:400"
  ["/etc/gshadow"]="0:0:400"
  ["/etc/sudoers.d/10-ocean-live"]="0:0:440"
  ["/root"]="0:0:750"
  ["/usr/local/bin/choose-mirror"]="0:0:755"
  ["/usr/local/bin/ocean-live-setup"]="0:0:755"
  ["/usr/local/bin/ocean-install"]="0:0:755"
  ["/usr/local/bin/ocean-post-install"]="0:0:755"
  ["/usr/local/bin/ocean-initcpio-extra"]="0:0:755"
  ["/usr/local/bin/ocean-ai-setup"]="0:0:755"
  ["/usr/local/bin/ocean-webapp"]="0:0:755"
  ["/usr/bin/ocean-look"]="0:0:755"
  ["/usr/bin/ocean-shift"]="0:0:755"
  ["/usr/bin/ocean-helper"]="0:0:755"
  ["/usr/lib/ocean/ocean-brand-apps"]="0:0:755"
  ["/usr/lib/ocean/ocean-ai-ask"]="0:0:755"
  ["/usr/bin/ocean-welcome"]="0:0:755"
  ["/usr/bin/ocean-get"]="0:0:755"
  ["/usr/bin/ocean-keys"]="0:0:755"
  ["/usr/bin/ocean-developer"]="0:0:755"
  ["/usr/bin/ocean-studio-settings"]="0:0:755"
  ["/usr/lib/ocean/ocean-dev-helper"]="0:0:755"
  ["/usr/lib/ocean/ocean-preinstall-apps"]="0:0:755"
  ["/usr/lib/ocean/ocean-gh-appimage"]="0:0:755"
  ["/usr/lib/ocean/ocean-update-status"]="0:0:755"
  ["/usr/bin/ocean-ai-settings"]="0:0:755"
  ["/usr/lib/ocean/nouveau-if-older-nvidia"]="0:0:755"
  ["/usr/lib/ocean-shift/ocean-shift-helper"]="0:0:755"
  ["/usr/lib/ocean-shift/ocean-shift-shortcut"]="0:0:755"
)
