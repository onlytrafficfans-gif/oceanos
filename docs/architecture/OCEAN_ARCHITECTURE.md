# Ocean OS architecture

Ocean OS is an Arch Linux based distribution produced as an **archiso
profile**. It does not fork the kernel or core packages; it selects,
configures and themes them, and adds a small set of Ocean tools.

## Layers

| Layer | Components |
|---|---|
| Firmware / boot | UEFI or BIOS, GRUB (`GRUB_DEFAULT=saved`, os-prober on), Plymouth `ocean` theme |
| Kernel | `linux-zen` (default), `linux-lts` (fallback / Safe mode), AppArmor + Landlock + Yama via `lsm=` |
| Graphics | Mesa + Vulkan (64 and 32-bit), `nvidia-open-dkms` |
| Storage | Btrfs subvolumes `@ @home @cache @log`, zstd compression, snapper, snap-pac, grub-btrfs; optional LUKS1 |
| Memory | zram (zram-generator), systemd-oomd |
| Services | NetworkManager, firewalld, PipeWire, bluetooth, power-profiles-daemon, libvirtd (socket), ollama |
| Session | SDDM (Wayland greeter) → KDE Plasma 6 on Wayland |
| Look | OceanDark/OceanLight, `org.ocean.desktop` look-and-feel, wallpapers, `ocean-look` layouts |
| Ocean tools | `ocean-look`, `ocean-shift`, `ocean-ai-setup`, `ocean-webapp`, `ocean-install` |
| Installer | Calamares 3.3 (AUR build), Ocean branding, post-install scripts |

## Privilege model
- Every Ocean GUI runs as the logged-in user and refuses to run as root.
- Privileged steps go through **polkit** to a small helper that accepts a
  fixed set of validated commands (today only Ocean Shift's helper).
- AI tools run as the user. None is given sudo or a polkit rule.

## Repository layout
```
profile/            archiso profile (profiledef.sh, packages.x86_64, airootfs/)
build.sh            builds Calamares from AUR, then mkarchiso
docker-build.sh     the same inside an Arch container on any Linux host
tests/              lint_profile.py, test_shift.py, fixtures/
docs/               audit, architecture, security, testing, releases
.github/workflows/  CI build, VM boot screenshots, manual publishing
```
