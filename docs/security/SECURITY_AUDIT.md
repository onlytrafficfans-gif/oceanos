# Security audit (initial)

Date: 2026-12-19. Static review only; nothing here has been observed on a
running system. No security score is given.

## In place (implemented, UNTESTED at runtime)
- firewalld enabled by default; Plasma firewall settings page included. The public zone adds only the kdeconnect service (1714-1764 TCP/UDP) so phones can find the PC; a phone must still be paired by hand before it can do anything.
- AppArmor, Landlock, Yama, lockdown and BPF LSMs in the kernel command line.
- Root account locked after install (`passwd -l root`); admin via `wheel` + sudo.
- Live-only passwordless sudo file is removed by the installer.
- pacman keyring initialised and populated on the installed system.
- Ocean Shift: GUI runs as user; root helper only via polkit with admin
  password in an active local session; fixed command set; strict argument
  validation; no shell; no reboot; logs to the journal (`ocean-shift` tag).
- CI no longer publishes releases automatically.

## Open risks
| ID | Risk | Severity | Plan |
|---|---|---|---|
| S1 | AUR packages (calamares, ckbcomp) are built from the latest PKGBUILD and served from an unsigned local repo (`TrustAll`) at build time | Medium | Pin PKGBUILD commits and source checksums; sign the local repo with a build key kept outside the repo |
| S2 | `ocean-ai-setup` runs vendor `curl \| bash` installers (Claude Code, Hermes Agent) and global npm installs | Medium | Show source and ask per tool; prefer pinned packages; user-level npm prefix instead of global |
| S3 | LUKS1 instead of LUKS2/argon2id so GRUB can unlock /boot | Medium | Long term: unencrypted /boot or UKI + systemd-boot with LUKS2 and TPM2 |
| S4 | No Secure Boot | Medium | Decide between shim + MOK and user-owned sbctl keys. Needs approval before any key is created |
| S5 | `sudo -E calamares` in the live session | Low | Replace with pkexec and a polkit action |
| S6 | Ollama listens on localhost at every boot | Low | Keep localhost-only; consider on-demand start |
| S7 | Chromium web-app profiles hold AI service logins | Info | Per-app profiles under the user's home; documented |

## Rules followed
No protection was turned off to make a feature work. No keys, tokens or
credentials exist in the repository.
