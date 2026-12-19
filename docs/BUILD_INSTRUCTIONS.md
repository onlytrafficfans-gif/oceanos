# Building Ocean OS

## Requirements
Linux with Docker (or Arch Linux), about 20 GB free disk, internet access to
the Arch mirrors and the AUR.

## Steps
```bash
python3 tests/lint_profile.py     # static checks, must say 0 FAIL
python3 tests/test_shift.py       # Ocean Shift tests
./docker-build.sh                 # or on Arch: sudo ./build.sh
```
The ISO appears in `out/`. Test it in a VM first: `./test-in-vm.sh`.

## In the cloud
`.github/workflows/build-iso.yml` runs the checks, builds the ISO, boots it
once in a UEFI virtual machine and keeps the ISO and boot screenshots as
private build files for 14 days. A public release is only created from a
manual run with "publish" ticked.

## Rules
Do not write a test ISO to a disk that holds data. Test boot changes
(Ocean Shift, installer, encryption) in a virtual machine first.
