# Ocean OS engineering status and task ledger

Last updated: 2026-12-19. This file is the persistent task ledger. Every task
keeps its ID for good; finished tasks are not deleted.

**Overall state:** the build profile, Ocean Shift and the automated checks
exist and pass their static and unit tests. **No ISO has been built or booted
yet**, so nothing below has been seen running on a real or virtual machine.
No completion percentage is given on purpose.

Status words: DONE (implemented and verified as far as stated), IMPLEMENTED
(written, not yet run on a system), PARTIAL, BLOCKED, NOT STARTED, OPEN RISK.
Test words: PASS, UNTESTED, HARDWARE DEPENDENT, N/A.

| ID | Task | Priority | Depends on | Status | Tests | Evidence | Limitations / remaining work |
|---|---|---|---|---|---|---|---|
| OCN-001 | Git baseline of the profile before any change | P0 | - | DONE | N/A | commit 4bd1487 | Repo is local to the build container until a GitHub repo is approved |
| OCN-002 | Static checker for the profile (`tests/lint_profile.py`) | P0 | 001 | DONE | PASS | 0 FAIL, 0 WARN, 179 packages | Static only, cannot prove packages exist in Arch repos today |
| OCN-003 | Fix live-session service link broken by the Nova rename | P0 | 002 | DONE | PASS (lint) | commit 8dd8232 | Runtime UNTESTED (needs ISO) |
| OCN-004 | Firewall on by default (firewalld + Plasma page) | P0 | - | IMPLEMENTED | UNTESTED | 8dd8232 | Needs boot test; zone defaults not reviewed per network type |
| OCN-005 | AppArmor enabled (lsm= on live and installed systems) | P1 | - | IMPLEMENTED | UNTESTED | 8dd8232 | Only distro default profiles; none written for Ocean apps yet |
| OCN-006 | Known-good fallback kernel (linux-lts) | P0 | - | IMPLEMENTED | UNTESTED | 8dd8232 | Doubles kernel/DKMS build time on updates |
| OCN-007 | Btrfs snapshots + bootable snapshots (snapper, snap-pac, grub-btrfs, overlayfs hook) | P0 | 006 | IMPLEMENTED | UNTESTED | 8dd8232 | Only when the user keeps Btrfs in the installer |
| OCN-008 | systemd-oomd | P2 | - | IMPLEMENTED | UNTESTED | 8dd8232 | - |
| OCN-009 | zswap disabled because zram is used | P1 | - | DONE | PASS (lint) | profiledef.sh, bootloader.conf | - |
| OCN-010 | Encrypted installs that GRUB can unlock (LUKS1) | P1 | - | IMPLEMENTED | UNTESTED | partition.conf | LUKS1 has a weaker key-derivation function than LUKS2/argon2id; see SECURITY_AUDIT |
| OCN-011 | Ocean Shift discovery (UEFI, GRUB incl. submenus, libvirt) | P0 | - | DONE | PASS (14 unit tests) | 0165cb2, tests/test_shift.py | Real firmware output varies by vendor; HARDWARE DEPENDENT |
| OCN-012 | Ocean Shift privileged helper + polkit action | P0 | 011 | IMPLEMENTED | PASS (test mode, 11 tests) | 0165cb2 | Not yet run as root against real efivarfs; needs VM then hardware |
| OCN-013 | Ocean Shift overlay (PyQt6, user, Cancel is default) | P0 | 011, 012 | IMPLEMENTED | UNTESTED | usr/bin/ocean-shift | Syntax-checked only; this build machine cannot draw Qt windows (no libEGL) |
| OCN-014 | F6 shortcut with Meta+F6 fallback on conflict | P1 | 013 | IMPLEMENTED | PASS (logic with fake kwriteconfig6) | ocean-shift-shortcut | Not tested inside Plasma; F6 also focuses address bars in apps |
| OCN-015 | One-time GRUB choice stays one-time on Btrfs | P0 | 012 | IMPLEMENTED | UNTESTED | ocean-shift-clear-once.service | GRUB cannot write grubenv on Btrfs; this service clears it after boot |
| OCN-016 | Virtual machines (QEMU/KVM, libvirt, virt-manager, OVMF, swtpm) | P1 | - | IMPLEMENTED | UNTESTED | packages, services | Users are added to `libvirt` group; ~600 MB more on the ISO |
| OCN-017 | CI: checks before build, VM boot screenshots, publish only by hand | P0 | 002 | IMPLEMENTED | UNTESTED | .github/workflows/build-iso.yml | Never run: no GitHub repo yet |
| OCN-018 | Build the ISO and boot it in a VM | P0 | 017 | BLOCKED | - | - | Waiting for the build-location decision; this container cannot reach archlinux.org and has no KVM |
| OCN-019 | Secure Boot | P1 | 018 | NOT STARTED | - | - | Needs a decision on keys (shim + MOK vs. user-enrolled sbctl keys); approval required before any key work |
| OCN-020 | Calamares built from AUR into an unsigned local repo | P1 | - | OPEN RISK | - | build.sh | Pin PKGBUILD commits and checksums, or sign the local repo |
| OCN-021 | AI tools installed with `curl \| bash` scripts | P1 | - | OPEN RISK | - | ocean-ai-setup | Prefer packages/npm with pinned versions; show the script source before running |
| OCN-022 | Competitive feature matrix | P2 | - | NOT STARTED | - | - | Web research |
| OCN-023 | Ocean Bridge (app compatibility: Flatpak, Distrobox, Wine/Proton, Waydroid) | P1 | 018 | NOT STARTED | - | - | No universal compatibility will be claimed |
| OCN-024 | Ocean Recovery app (restore snapshots, safe mode) | P1 | 007, 015 | NOT STARTED | - | - | Snapshot and safe-kernel plumbing already exist |
| OCN-025 | Ocean Update (staged updates with snapshot before) | P1 | 007 | PARTIAL | - | snap-pac takes pre/post snapshots | No GUI or news check yet |
| OCN-026 | Ocean Security center | P2 | 004, 005 | NOT STARTED | - | - | Must show real states only, no score |
| OCN-027 | Ocean Intelligence (AI layer, no root) | P2 | - | PARTIAL | - | AI menu, ollama, ocean-ai-setup | No system-level assistant yet; must never get unrestricted root |
| OCN-028 | Ocean Control Center | P2 | - | NOT STARTED | - | - | - |
| OCN-029 | Performance profiles | P2 | - | PARTIAL | - | power-profiles-daemon, gamemode | No Ocean UI or benchmarks |
| OCN-030 | Hardware compatibility testing | P1 | 018 | BLOCKED | HARDWARE DEPENDENT | - | Needs real machines |
| OCN-031 | Final audit and release checklist | P0 | all | NOT STARTED | - | - | No release without explicit approval |
| OCN-033 | Ocean icon themes: owner's 19 3D icons on top of Colloid (GPL-3.0, pinned, gold folders) | P2 | - | IMPLEMENTED | PASS (10 checks incl. theme lookup at 16-256 px) | tools/icons/, tests/test_icons.py | Not yet seen in Plasma; icons without a 3D version use Colloid |
| OCN-034 | Clean desktop: no desktop icons, Apps button alone bottom-left; left-edge centered column = Home, Internet, open apps, Trash, see-through shadowless panel style | P2 | - | IMPLEMENTED | PASS (6 static checks) | tests/test_desktop.py, desktoptheme/ocean-*, layouts | Not yet seen in Plasma; tray/clock text sits straight on the wallpaper |
| OCN-035 | Zorin OS Pro parity: office, Wine, KDE Connect, Deskflow, KRdp and 11 smaller apps; 10 Ocean Look layouts | P2 | - | IMPLEMENTED | PASS (static checks; package names checked on archlinux.org via search) | packages.x86_64, layouts, tests/test_desktop.py | Not built yet; casting, OneDrive, Windows-installer helper not available |
| OCN-036 | Ocean Helper (Windows installer helper) + Ocean names for built-in apps | P2 | - | IMPLEMENTED | PASS (7 checks: matching, database, default handler, branding hook) | usr/bin/ocean-helper, usr/lib/ocean-helper, tests/test_helper.py | Window not render-tested; Polar has no Linux build |
| OCN-037 | Older hardware: nouveau fallback for pre-Turing NVIDIA, printer/scanner/fingerprint drivers, old Intel video decode | P1 | - | IMPLEMENTED | PASS (5 checks incl. GPU picker on fake sysfs) | usr/lib/ocean/nouveau-if-older-nvidia, tests/test_hardware.py | Not tried on real old hardware; Broadcom wl Wi-Fi not shipped (its blacklist breaks brcmfmac cards); full-speed legacy NVIDIA needs nvidia-580xx (AUR) |
| OCN-038 | Chat button: home-screen AI chat with Claude, ChatGPT or local Ollama; Ocean AI Settings for own keys | P1 | - | IMPLEMENTED | PASS (12 checks, fake server) | usr/share/plasma/plasmoids/org.ocean.assistant, usr/lib/ocean/ocean-ai-ask, usr/lib/ocean-ai, usr/bin/ocean-ai-settings, tests/test_ai.py | Widget and settings window never drawn (no Plasma/Qt display here); never called the real Claude/OpenAI APIs; popup cannot be dragged (Plasma panel popups are fixed) |
| OCN-039 | Update status backend (last upgrade + available updates) for the menu updates card | P1 | - | IMPLEMENTED | PASS (6 checks, fake checkupdates) | usr/lib/ocean/ocean-update-status, tests/test_update.py | No UI yet in the real OS: needs the custom Ocean menu (decision pending). AUR packages (brave-bin, calamares) are not counted |
| OCN-040 | Ocean Welcome: 6 first-login questions (role, what you make, AI + 18+ opt-in, phone pairing, look, Core/Pro) -> saved top apps and section order, Pro/18+ apps shown or hidden for this user only, light/dark + accent applied, KDE Connect opened to pair | P1 | - | IMPLEMENTED | PASS (15 checks) + window drawn offscreen (all 7 pages) | usr/bin/ocean-welcome, usr/lib/ocean-welcome, tests/test_welcome.py | Kickoff can't read the saved top apps/section order: the custom Ocean menu (decision pending) uses them. Skipped on the live USB. Replaces the Ocean Look first-login window (Ocean Look opens from the last page). Core/Pro is a free choice until the Core/Pro decision is answered |
| OCN-041 | New apps: OpenShot, Flowblade, GParted, Impression, BleachBit, Code - OSS, Docker (off by default), GitHub CLI, Android tools; web apps CapCut, Meta AI, Perchance (18+, hidden), iPhone testing (Appetize), GitHub, Supabase; Ocean Get downloads Waveform, LosslessCut, GitHub Desktop, Android Studio from Flathub per user on first open, and opens download pages for DaVinci Resolve and Ventoy | P1 | - | IMPLEMENTED | PASS (catalog/launcher checks; package names and Flathub ids checked via search) | packages.x86_64, usr/bin/ocean-get, usr/share/ocean/get/apps.json | Not built yet. CapCut has no Linux app (web only); Apple's iPhone simulator only runs on macOS; DaVinci Resolve and Ventoy can't be shipped (license / not in Arch repos); Waveform Pro is a paid upgrade; Docker needs `systemctl enable --now docker` and group membership, which Ocean does not do for you |
| OCN-032 | Ocean Look layout app render test | P1 | 018 | IMPLEMENTED | UNTESTED | usr/bin/ocean-look | Same Qt limitation as OCN-013 |
