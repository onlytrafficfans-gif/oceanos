# Ocean OS 0.1

![Ocean OS default wallpaper: golden sand with waves at the edges and the embossed Ocean OS monogram with the words "Ocean OS"](docs/images/ocean-os-wallpaper.jpg)

Ocean OS is a desktop Linux distribution published by MV1 (Metallic V1). It is built on Arch Linux, a rolling release, so you get new kernels, graphics drivers and desktop software as they come out, without big yearly upgrades.

> **Status: pre-release.** The ISO has not yet been built or tested in a virtual machine. See [known issues](docs/releases/KNOWN_ISSUES.md).

## What's inside

| Part | What we picked | Why | Easy to change? |
|---|---|---|---|
| Base | Arch Linux (rolling) | Always the newest software | - |
| Kernel | **linux-zen**, plus **linux-lts** as a fallback in the boot menu | Zen is tuned for smooth desktop and gaming; LTS is there if an update ever breaks Zen | Yes, see "Changing things" |
| AMD / Intel graphics | Latest Mesa + Vulkan, 32-bit too | Best open drivers, needed for Steam | - |
| NVIDIA graphics | **nvidia-open-dkms**, with the open nouveau driver used automatically on older cards | NVIDIA's own open driver for RTX 20 / GTX 16 and newer | - |
| Desktop | **KDE Plasma 6 on Wayland** | The most customizable desktop, HDR, VRR, modern graphics stack | Hyprland is the alternative |
| Look | "Ocean Dark" / "Ocean Light" teal and sand theme, the Ocean OS beach wallpaper and gold logo, Ocean icons with the Ocean 3D icon set, Inter font, a clean desktop (Apps button bottom-left, Home/Internet/Trash on the left edge, clock top-right, no shadows), custom boot splash | Polished out of the box | Everything is in System Settings |
| **Ocean Look** | Pick one of 10 layouts with picture previews, light/dark, accent colours and effects | Layout picker with more choices and instant switching | Layouts live in `profile/airootfs/usr/share/ocean/layouts/` |
| **Ocean Welcome** | First login asks what you do (artist, business, student, developer, gamer...) and puts the apps you need first. Choose Core or Pro; Pro and 18+ apps can be hidden | - | Run it again from the menu |
| Boot | Plymouth boot animation, quiet boot | Clean startup, no scrolling text | - |
| Login screen | SDDM running on Wayland, Ocean wallpaper | Modern, matches the desktop | - |
| Installer | **Calamares** (graphical) | Click-through installer like Ubuntu's | - |
| Disk | **Btrfs** with compression and snapshot-ready layout, optional encryption | Modern, saves space, ready for snapshots | ext4 / xfs selectable in the installer |
| Memory | zram (compressed RAM swap) | Fast, no swap partition needed | - |
| Audio | PipeWire | The current standard | - |
| Gaming | Steam, Gamescope, MangoHud, GameMode | Ready to play | Delete that block in the package list |
| **Studio** menu | Video, Music & audio, Photo & design and 3D in one menu. Kdenlive, Shotcut, Flowblade, OBS, HandBrake, Blender, Krita, GIMP, Inkscape, darktable, Ardour, Audacity, MuseScore, Hydrogen, Mixxx and more are installed. **Waveform** and **Pro Wave** install by themselves the first time the computer is online; DaVinci Resolve and Fender Studio Pro open their official download pages. Plus instruments and effect plugins, and the Cardinal modular synth, and REAPER, Bitwig, Natron, Upscayl and OpenShot on request. **Ocean Studio Settings** lets you hide apps, reorder the sections, set audio latency and sample rate, pick default apps and check the system for crackle-free audio | Everything for creators | Delete blocks in the package list |
| AI apps | ChatGPT, Claude, Gemini, Grok, Manus, Muse and Perplexity each open in their own app window from an **AI** menu. Sign in with your own account or subscription | Official Linux apps for ChatGPT and Claude only come for Ubuntu, Debian and Fedora so far | - |
| Local AI | Ollama runs AI models on your own PC, with no internet and no subscription | Private and free | - |
| AI setup | **Ocean AI Setup** (in the AI menu) installs Claude Code, Codex CLI, Gemini CLI, OpenClaw, Hermes Agent, the Hermes 3 local model, GPU speed-up for local AI, the Alpaca chat app and a starter model | These tools update very often, so they get installed fresh instead of being baked into the ISO | Run it again any time |
| Apps | **Brave** (default browser), Chromium (for the AI app windows), Ocean Files, Ocean Terminal (Ghostty, tuned), Kate, LibreOffice, Ocean Store (Discover + Flatpak), Ocean Helper for Windows .exe files (with Wine), KDE Connect for your phone | Everyday basics | Edit the package list |
| Developer | **Developer** menu with VS Code, GitHub Desktop, Docker, GitHub CLI and web apps (Vercel, Supabase, Firebase...). **Developer Mode** turns on SSH, Docker and toolchains. **Ocean Keys** stores passwords and API keys in the system keyring and reminds you to rotate them | - | - |
| Security | Firewall on, AppArmor, ClamAV virus scanner, Btrfs snapshots you can boot back into | - | - |

## How to build the ISO

You need **Linux with Docker** (on Windows, use WSL2 with Docker Desktop).
About 20 GB of free space and a decent internet connection.

```bash
tar xzf ocean-os-profile.tar.gz
cd ocean
./docker-build.sh
```

That's it. After 20 to 60 minutes the ISO appears in the `out/` folder.

Already on Arch Linux? You can skip Docker: `sudo ./build.sh`

## How to try it

* **In a virtual machine (safest):** on Linux with QEMU installed, run
  `./test-in-vm.sh`. Or create a VM in VirtualBox / VMware, give it 8 GB RAM
  and 60 GB disk, turn on EFI, and boot the ISO.
* **On a real PC:** write the ISO to a USB stick with
  [Ventoy](https://www.ventoy.net) or balenaEtcher, then boot from it.
  You land on the live desktop; double-click **Install Ocean OS** to install.

## Changing things

| I want to... | Edit this |
|---|---|
| Add or remove apps | `profile/packages.x86_64` (one name per line) |
| Change colors | `profile/airootfs/usr/share/color-schemes/OceanDark.colors` |
| Change the wallpaper | Replace the images in `profile/airootfs/usr/share/wallpapers/Ocean/contents/images/` |
| Change the panel / dock layout | `profile/airootfs/usr/share/plasma/look-and-feel/org.ocean.desktop/contents/layouts/` |
| Change the AI apps in the menu | `profile/airootfs/usr/share/applications/ocean-ai-*.desktop` |
| Change what AI Setup offers | `profile/airootfs/usr/local/bin/ocean-ai-setup` |
| Change desktop effects | `profile/airootfs/etc/xdg/kwinrc` |
| Change the logo | `profile/airootfs/usr/share/icons/hicolor/.../ocean-logo.*` |
| Change installer text / slides | `profile/airootfs/etc/calamares/branding/ocean/` |
| Use the normal Arch kernel instead of zen | In `packages.x86_64` swap `linux-zen` and `linux-zen-headers` for `linux` and `linux-headers`. Then replace `linux-zen` with `linux` in `profile/efiboot`, `profile/grub`, `profile/syslinux`, `profile/airootfs/etc/calamares/modules/bootloader.conf` and `profile/airootfs/usr/local/bin/ocean-post-install` |
| Use the classic X11 login screen | Delete the `[General]` and `[Wayland]` parts of `profile/airootfs/etc/sddm.conf.d/10-ocean.conf` |

## Known limits of this first version

* **The ISO is big** (probably 8 to 10 GB) because of the creative and AI apps. Use a 16 GB+ USB stick and give a VM at least 80 GB of disk.
* **No accounts are built in.** Your subscriptions (ChatGPT Plus, Claude Pro, Gemini, SuperGrok, Manus, Meta Muse) are used by signing in inside each app.

* **Not test-built yet.** It was written and checked (automatic tests, script and launcher checks) without an Arch machine.
  The first real build may need small fixes (a renamed package, for example).
* **Secure Boot** must be turned off in the PC's firmware settings to boot it.
* **Older NVIDIA cards** (GTX 10-series and older) use the open nouveau driver: fine for desktop use, slower for games.
* The `example.com` web links in the installer and `os-release` are
  placeholders until you have a website.
* Live USB login is user `live` with no password.

## Folder map

```
ocean/
├── build.sh            builds the ISO (on Arch)
├── docker-build.sh     builds the ISO anywhere with Docker
├── test-in-vm.sh       boots the ISO in a VM
└── profile/            the distro itself (an "archiso profile")
    ├── profiledef.sh       ISO name, boot settings
    ├── packages.x86_64     every package on the system
    ├── pacman.conf         package sources
    ├── efiboot, grub, syslinux   live USB boot menus
    └── airootfs/       files copied onto the system as-is
        ├── etc/calamares/      the installer
        ├── etc/xdg/            desktop defaults
        ├── etc/sddm.conf.d/    login screen
        └── usr/share/          theme, wallpaper, logo, splash
```

## Contributing

Bug reports, feature ideas and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md) for build and test steps, and please read the [Code of Conduct](CODE_OF_CONDUCT.md). Report security problems privately as described in [SECURITY.md](SECURITY.md).

## License

Ocean OS is free software under the GNU General Public License, version 3 or later. See [LICENSE](LICENSE), [NOTICE](NOTICE) for third-party credits, and [TRADEMARK.md](TRADEMARK.md) for the names and logo.
