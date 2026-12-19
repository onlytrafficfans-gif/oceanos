# Test results

## 2026-12-19, build container (no KVM, no Arch mirrors)

| Suite | Result | Notes |
|---|---|---|
| `tests/lint_profile.py` | PASS: 0 FAIL, 0 WARN, 179 packages | Symlinks, permissions, bash/Python syntax, YAML/JSON, Calamares configs, desktop files, branding |
| `tests/test_shift.py` | PASS: 25 of 25 | Helper run as an unprivileged user in test mode with fake efibootmgr/grub-reboot |
| `ocean-shift-shortcut` conflict logic | PASS: 2 of 2 cases | F6 free → F6; F6 used by KWin → Meta+F6 (fake kwriteconfig6) |
| Polkit policy XML | PASS | Parsed; defaults no/no/auth_admin_keep |
| Workflow YAML | PASS (parses) | Not run on GitHub |

## Not yet tested (blocked)
| What | Blocked by |
|---|---|
| ISO build | No build environment yet (decision pending) |
| Live boot, installer, encryption, snapshots, firewall, AppArmor | ISO build |
| Ocean Shift in UEFI and BIOS VMs, then on hardware with Windows | ISO build, then hardware |
| Ocean Look and Ocean Shift on screen | Needs a graphical session |
| NVIDIA / AMD / Intel graphics | Real hardware |
