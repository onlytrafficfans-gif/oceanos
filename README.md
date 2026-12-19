# Ocean OS (version 0.1, first draft)

Ocean is your own Linux distro, built on Arch Linux. Arch is "rolling", which
means you always get the newest kernel, graphics drivers and desktop as soon
as they come out, with no big yearly upgrades.

> The name, wallpaper and logo come from the Ocean OS artwork (sand, waves and the OS monogram).
> The colors are ocean teal with sand gold.

## What's inside

| Part | What we picked | Why | Easy to change? |
|---|---|---|---|
| Base | Arch Linux (rolling) | Always the newest software | - |
| Kernel | **linux-zen** *(guess)* | Tuned for smooth desktop and gaming | Yes, see "Changing things" |
| AMD / Intel graphics | Latest Mesa + Vulkan, 32-bit too | Best open drivers, needed for Steam | - |
| NVIDIA graphics | **nvidia-open-dkms** | NVIDIA's own open driver, built for whatever kernel you use | Works on RTX 20 / GTX 16 series and newer only |
| Desktop | **KDE Plasma 6 on Wayland** *(guess)* | The most customizable desktop, HDR, VRR, modern graphics stack | Hyprland is the alternative |
| Look | "Ocean Dark" teal and sand theme, the Ocean OS beach wallpaper and monogram logo, Papirus icons, Inter font, floating dock-style panel, blur and wobbly windows, custom splash screen | Polished out of the box | Everything is in System Settings |
| **Ocean Look** | An app that opens on first login (and lives in the menu). Pick one of 5 layouts with picture previews: **Ocean Dock**, **Modern** (Windows 11 style), **Classic** (Windows 10 style), **Studio** (macOS style), **Focus** (minimal). Also light/dark, 8 accent colours and effects on/off | Like Zorin's layout picker, but with more choices and instant switching | Layouts live in `profile/airootfs/usr/share/ocean/layouts/` |
| Boot | Plymouth boot animation, quiet boot | Clean startup, no scrolling text | - |
| Login screen | SDDM running on Wayland, Ocean wallpaper | Modern, matches the desktop | - |
| Installer | **Calamares** (graphical) | Click-through installer like Ubuntu's | - |
| Disk | **Btrfs** with compression and snapshot-ready layout, optional encryption | Modern, saves space, ready for snapshots | ext4 / xfs selectable in the installer |
| Memory | zram (compressed RAM swap) | Fast, no swap partition needed | - |
| Audio | PipeWire | The current standard | - |
| Gaming | Steam, Gamescope, MangoHud, GameMode | Ready to play | Delete that block in the package list |
| Creative studio | **Photo/design:** Krita, GIMP, Inkscape, darktable, RawTherapee, digiKam, MyPaint, Scribus, FontForge. **Video/3D:** Kdenlive, Shotcut, OBS Studio, HandBrake, Synfig, Blender, FreeCAD, Godot. **Music:** Audacity, Ardour, LMMS, Hydrogen, MuseScore, Mixxx, Carla, Surge XT, ZynAddSubFX, qpwgraph, EasyEffects, plus low-latency audio settings | Everything installed and ready | Delete blocks in the package list |
| AI apps | ChatGPT, Claude, Gemini, Grok, Manus, Muse and Perplexity each open in their own app window from an **AI** menu. Sign in with your own account or subscription | Official Linux apps for ChatGPT and Claude only come for Ubuntu, Debian and Fedora so far | - |
| Local AI | Ollama runs AI models on your own PC, with no internet and no subscription | Private and free | - |
| AI setup | A **Ocean AI Setup** icon on the desktop installs Claude Code, Codex CLI, Gemini CLI, OpenClaw, Hermes Agent, the Hermes 3 local model, GPU speed-up for local AI, the Alpaca chat app and a starter model | These tools update very often, so they get installed fresh instead of being baked into the ISO | Run it again any time |
| Apps | Firefox, Chromium, Dolphin, Konsole, Kate, Discover (+ Flatpak), and others | Everyday basics | Edit the package list |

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

* **Not test-built yet.** It was written without access to an Arch machine.
  The first build may need small fixes (a renamed package, for example).
* **Secure Boot** must be turned off in the PC's firmware settings to boot it.
* **Older NVIDIA cards** (GTX 10-series and older) need a different driver.
* The `example.com` web links in the installer and `os-release` are
  placeholders until you have a website.
* Live USB login is user `live` with no password.

## Folder map

```
ocean/
├── build.sh            builds the ISO (on Arch)
├── docker-build.sh     builds the ISO anywhere with Docker
├── test-in-vm.sh       boots the ISO in a VM
├── rename.sh           renames the distro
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
