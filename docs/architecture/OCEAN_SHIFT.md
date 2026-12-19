# Ocean Shift

Ocean Shift lets a user choose another operating system to start, or open a
virtual machine, from inside Ocean OS.

**What it does not do:** a physical operating system cannot start without a
restart, and Ocean Shift never claims otherwise. It never changes the default
OS, the firmware boot order, partitions or any other system's files.

## Parts
| File | Runs as | Job |
|---|---|---|
| `/usr/bin/ocean-shift` | user | Full-screen picker (PyQt6) |
| `/usr/lib/ocean-shift/oceanshift/discovery.py` | user | Read-only discovery |
| `/usr/lib/ocean-shift/ocean-shift-helper` | root via pkexec | Sets a one-time boot choice |
| `/usr/share/polkit-1/actions/org.oceanos.shift.policy` | - | Admin password, active local session only |
| `/usr/lib/ocean-shift/ocean-shift-shortcut` | user, first login | F6 (or Meta+F6 if F6 is taken) |
| `ocean-shift-clear-once.service` | root at boot | Clears a used GRUB one-time choice |

## Flow
1. Discovery: UEFI systems from `efibootmgr -v` (firmware devices such as PXE
   and USB are skipped; disabled or loader-less entries are shown greyed with
   the reason). BIOS systems from the GRUB menu. Safe mode is the `linux-lts`
   GRUB entry (submenu ids like `advanced>lts` are handled). VMs from `virsh`.
2. The user picks a card. Virtual machines start with `virsh start` and open
   in virt-manager, with no restart.
3. For a physical system a dialog explains the restart. **Cancel is the
   default button.** Options: Restart now, Next time I restart, Cancel.
4. `pkexec ocean-shift-helper bootnext XXXX` (UEFI) or `grub-once ID`.
   The helper checks the entry exists, is active and has a loader, refuses
   while pacman, cryptsetup, mkinitcpio, grub-install, fwupd, snapper, btrfs,
   dd or mkfs are running, then re-reads the firmware to confirm BootNext.
5. Restart now asks Plasma to log out and reboot (`org.kde.Shutdown
   logoutAndReboot`), so apps can save. If that is unavailable the user is
   told to restart when ready; Ocean Shift never forces a reboot.

## Helper exit codes
0 ok · 2 bad input · 3 entry missing/disabled/broken · 4 system busy ·
5 tool failed · 6 firmware did not keep BootNext · 77 not run through pkexec.

## Testing
Unit and helper tests: `python3 tests/test_shift.py` (fake efibootmgr and
grub-reboot; the machine's own firmware is never touched). Still needed, in
this order: UEFI VM with a second OS (OVMF), BIOS VM, then real hardware with
Windows dual boot. Some firmware ignores BootNext; the helper detects that
when the value does not stick, but firmware that accepts and then ignores it
can only be found on hardware.
