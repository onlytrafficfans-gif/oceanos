# Initial system audit

Date: 2026-12-19. Subject: the Ocean OS archiso profile at commit 4bd1487
(the state before engineering work). Method: read-only review of every file
plus `tests/lint_profile.py`. **No ISO could be built or booted** in the audit
environment (no Arch mirrors reachable, no KVM), so every runtime behaviour is
UNTESTED until OCN-018 is done.

Classifications: PASS, FAIL, PARTIAL, MISSING, OUTDATED, SECURITY RISK,
EXPERIMENTAL, UNTESTED, HARDWARE DEPENDENT.

## Findings

| # | Area | Finding | Class | Action |
|---|---|---|---|---|
| A1 | Live session | `multi-user.target.wants/ocean-live-setup.service` pointed to `nova-live-setup.service`, so live setup never ran | FAIL | Fixed in 8dd8232 |
| A2 | Network security | No firewall installed or enabled | MISSING | firewalld added, enabled (8dd8232) |
| A3 | MAC | AppArmor not enabled | MISSING | Added to `lsm=` and enabled (8dd8232) |
| A4 | Kernel | Only linux-zen; a bad zen or NVIDIA DKMS build leaves no bootable kernel | MISSING | linux-lts fallback (8dd8232) |
| A5 | Rollback | Btrfs layout existed but no snapshots or bootable snapshots | MISSING | snapper, snap-pac, grub-btrfs (8dd8232) |
| A6 | Memory | zram and zswap both active (zswap in front of zram is wasted work) | FAIL | zswap disabled |
| A7 | Out-of-memory | No userspace OOM handling | MISSING | systemd-oomd enabled |
| A8 | Encryption | GRUB cannot unlock LUKS2 with argon2id, which is what Calamares makes by default; encrypted installs would not boot | FAIL | LUKS1 set (8dd8232); trade-off in SECURITY_AUDIT |
| A9 | Supply chain | Calamares and ckbcomp built from AUR into a local repo with `SigLevel = Optional TrustAll` | SECURITY RISK | Open (OCN-020) |
| A10 | Supply chain | `ocean-ai-setup` runs vendor `curl \| bash` installers | SECURITY RISK | Open (OCN-021) |
| A11 | Live installer | `ocean-install` uses `sudo -E calamares` (whole user environment passed to root) | SECURITY RISK (low, live only) | Open, documented |
| A12 | Boot security | No Secure Boot support | MISSING | OCN-019, needs a key decision |
| A13 | Login | SDDM greeter on Wayland | EXPERIMENTAL | Kept; X11 greeter is the fallback if it fails in testing |
| A14 | Services | Ollama starts at every boot even if never used | PARTIAL | Kept; consider socket or on-demand start |
| A15 | Packaging | Custom pacman.conf in airootfs will create `.pacnew` drift on updates | PARTIAL | Documented in KNOWN_ISSUES |
| A16 | CI | Workflow published a public release on every push | SECURITY RISK (policy) | Fixed: manual opt-in only |
| A17 | Multi-OS | No way to pick another OS except the firmware menu | MISSING | Ocean Shift (0165cb2) |
| A18 | Drivers | nvidia-open-dkms only supports RTX 20 / GTX 16 and newer | HARDWARE DEPENDENT | Documented |
| A19 | Branding | Wallpapers, logo, Plymouth, SDDM, colour schemes present and consistent | PASS (static) | Preserved unchanged |
| A20 | Ocean Look | Layout app present; never drawn on screen | UNTESTED | OCN-032 |
| A21 | Everything at runtime | ISO never built | UNTESTED | OCN-018 |

## What was not changed
Branding, logos, wallpapers, the layout set, the app selection and the
installer flow were kept as they were, as the audit found no defect in them.
