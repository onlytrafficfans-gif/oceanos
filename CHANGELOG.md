# Changelog

All notable engineering changes to the Ocean OS build profile.

## Unreleased

### 2026-12-19: Ocean icons
- New **Ocean** icon theme (dark) and **Ocean-Light**, now the default. Drawn
  for Ocean OS in brushed silver and gold: silver folders with a gold back
  and engraved emblems for every standard place, trash, and minimal gold and
  silver line icons on graphite tiles for Files, Terminal, Settings, Software, Text editor,
  Calculator, System monitor, Images, Documents, Screenshot, Archives, Ocean
  Look and Ocean Shift. Anything not drawn falls back to Papirus.
- Ocean Look switches between Ocean and Ocean-Light with dark/light mode.
- Generator `tools/icons/make_icons.py`, preview `tools/icons/preview.py`,
  checks `tests/test_icons.py`.

### 2026-12-19: Ocean Shift (commit 0165cb2)
- Added **Ocean Shift** (`ocean-shift`, menu and F6): lists other installed
  systems (from UEFI boot entries, or the GRUB menu on BIOS), a "Safe mode"
  restart into the fallback kernel, and virtual machines.
- Physical systems are set as a **one-time** next boot. The default OS and the
  firmware boot order are never changed. The restart goes through the
  desktop's normal log-out, so apps can save or object.
- The confirmation dialog defaults to Cancel; no single key restarts the PC.
- New root helper `/usr/lib/ocean-shift/ocean-shift-helper`, reachable only
  through polkit (`org.oceanos.shift.set-next-boot`, admin password, active
  local session). It validates every argument against the live system,
  refuses while updates or disk tools are running, and never reboots.
- New `ocean-shift-clear-once.service`: GRUB cannot save its state on Btrfs,
  so a one-time GRUB choice would otherwise repeat forever.
- GRUB menu parsing understands submenus (where Arch puts extra kernels).
- Added QEMU/KVM, libvirt, virt-manager, OVMF and swtpm; new users join `libvirt`.
- CI: checks and tests run before every build; each build is booted once in a
  UEFI VM and screenshots are kept; publishing a release now needs a manual
  run with "publish" ticked (it used to publish on every push).
- Tests: `tests/test_shift.py` (25 tests, fixtures for single-OS, Windows dual
  boot, several Linux installs, broken/disabled entries, invalid input,
  update-in-progress, firmware refusing BootNext).

### 2026-12-19: stability and security fixes (commit 8dd8232)
- Fixed: the live session setup service was never started (link still pointed
  to the old Nova name).
- Added firewalld (on by default) with the Plasma firewall page.
- Enabled AppArmor through the kernel `lsm=` list.
- Added `linux-lts` as a known-good fallback kernel next to `linux-zen`.
- Btrfs installs get snapper timeline snapshots, snapshots before and after
  every package change (snap-pac), and bootable snapshots in the GRUB menu
  (grub-btrfs with the overlayfs hook).
- Enabled systemd-oomd; disabled zswap because zram is used.
- Encrypted installs use LUKS1 so GRUB can unlock /boot.
- Added `tests/lint_profile.py` static checks.

### 2026-12-18: baseline (commit 4bd1487)
- State of the profile before the engineering audit: Ocean branding, Ocean
  Look, creative studio, AI menu, Calamares installer.
