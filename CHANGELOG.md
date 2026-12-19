# Changelog

All notable engineering changes to the Ocean OS build profile.

## Ocean Studio (OCN-051)
- New app Ocean Studio Settings: show or hide each studio app, order or hide the Studio sections, audio latency (5 presets) and sample rate, which app opens videos/songs/pictures/RAW/SVG/MIDI, extra studio downloads, and a health check (realtime group, real-time priority, memory locking, PipeWire, power mode) with fix buttons. Only the user's own files change; joining the realtime group goes through the fixed pkexec helper.
- System PipeWire config allows 44.1/48/88.2/96 kHz without resampling and buffers down to 32 frames; the default buffer stays safe.
- 27 more studio packages (instruments, effect plugins, DAWs, animation, subtitles, panoramas, HDR, filters, fonts). REAPER, Bitwig Studio, Natron, Upscayl, Cardinal and OpenShot download from Flathub when opened.

## CI on the private repo (OCN-050)
- Pushes run the tests and check every package name in an Arch container and every Flathub id. The ISO builds only when started by hand. The first CI run found two real problems, both fixed: git does not keep the empty /root folder, and OpenShot is not in Arch's official repos.

## Audit pass (OCN-049)
- Checked every shell script (shellcheck), Python file (pyflakes, compile), launcher (desktop-file-validate, Exec and Icon targets), file permission, systemd unit and symlink.
- Fixed: the GitHub downloader accepted `..` as a project name; the first-boot installer would retry forever if Pro Wave stopped publishing a Linux AppImage (now exit code 3 = skip); unused imports in Ocean Look; README brought up to date.

## Pro Wave (OCN-048)
- `ocean-gh-appimage`: downloads the newest release AppImage of a GitHub project, checks the published SHA-256 when there is one, never runs it.
- Pro Wave installs on the first online boot (with Waveform) and has a Studio > Music and audio entry. Added `fuse2` for AppImages.

## Studio and Developer menu sections, Waveform instead of LMMS (OCN-047)
- Merged menu file: the Graphics and Multimedia sections are replaced by Studio, which has five layers inside it. Development is shown as Developer.
- LMMS removed. Waveform Free is installed by ocean-preinstall-apps.service (system Flatpak, retried every 15 minutes until it succeeds). The service is enabled only on installed systems, by ocean-post-install.
- Added a Fender Studio Pro entry. Ocean Helper's FL Studio entry now points to Waveform.

## Second app batch (OCN-046)
- Packages: discord, telegram-desktop, clamav, clamtk, rkhunter, lynis. clamav-freshclam is enabled so virus signatures stay up to date.
- Screen Recorder launcher (`spectacle --record region`).
- Web apps: Replit, YouTube, Cash App, Stripe, Shopify, Vercel, Hostinger, Base44, Expo, Firebase, Google Play Console, Facebook, Instagram, WhatsApp.
- Ocean Get: AnyDesk and Visual Studio Code (Microsoft build), both from Flathub; Pinokio opens its release page.

## Developer Mode, Ocean Keys, Ocean Terminal, more apps (OCN-042 to OCN-045)
- Developer Mode app with a polkit helper (`org.oceanos.dev.manage`, password each time). The helper can only: switch Docker, the docker group (for the person asking, taken from PKEXEC_UID) or SSH (with its firewall rule) on and off; raise the file-watch limit; and install toolchains from a fixed list. Things that need no password: Git identity, SSH key, developer folders on PATH (environment.d), versions, and listening ports.
- Ocean Keys: secrets are stored in the keyring through secret-tool, and the list holds no secrets (file mode 600). Rotation reminder at login; the old key is kept until you confirm; a link to Chat keeps the Claude/OpenAI key in step.
- Ocean Terminal is now Ghostty (Ocean theme, blur, splits, drop-down) with a zsh setup (suggestions, syntax highlighting, fzf, zoxide, eza, bat, Starship, fastfetch). It is the default KDE terminal. Konsole keeps its own name; Ark is renamed Ocean Archive.
- Packages: ghostty, starship, zsh-autosuggestions, zsh-syntax-highlighting, zsh-completions, fzf, zoxide, eza, bat, fd, ripgrep, btop, fastfetch, tmux, openssh (off), remmina, freerdp, unrar, 7zip, libsecret.
- Web apps: Kimi, Suno, Google Flow, Kling, Figma, Ocean App Builder (Bolt).
- Ocean Get: Zoom and RustDesk (Flathub), LTX Desktop (official AppImage into ~/Applications), Antigravity and FL Studio (information and download pages).
- Ocean Welcome: Kimi added to the AI choices.
- Tests: tests/test_devkeys.py (18). The Developer Mode and Ocean Keys windows were drawn offscreen.

## Ocean Welcome and new apps (OCN-040, OCN-041)
- Added Ocean Welcome (`ocean-welcome`), shown once at first login (not on the live USB). It asks six questions: who you are, what you make, which AI you use (with an 18+ opt-in that is off by default), whether to pair your phone, your look, and Core or Pro. Answers go to `~/.config/ocean/welcome.json` with your top apps and section order for the menu.
- Pro and 18+ launchers are tagged `X-Ocean-Pro` / `X-Ocean-Adult` and shown or hidden per user via copies in `~/.local/share/applications`, marked `X-Ocean-Welcome-Override`. Copies made by anyone else are never changed.
- The Ocean Look first-login autostart is replaced by Ocean Welcome; Ocean Look opens from its last page.
- Packages: openshot, flowblade, gparted, impression, bleachbit, code, docker, docker-compose, docker-buildx, github-cli, android-tools. Docker's service is not enabled.
- Web apps: CapCut, Meta AI, Perchance (hidden unless 18+ is on), iPhone Testing (Appetize), GitHub, Supabase.
- Added Ocean Get (`ocean-get`), which opens optional apps. If an app is missing, it asks first and then installs it from Flathub for this user only: Waveform, LosslessCut, GitHub Desktop and Android Studio. For DaVinci Resolve and Ventoy it opens the official download page and explains why they are not included.
- Tests: tests/test_welcome.py (15). The welcome window was drawn offscreen and all seven pages were checked.

## Unreleased

### 2026-12-19: Update status for the menu's updates card
- Owner wants a live software updater under "Good morning" in the menu that
  shows when you last updated and whether new updates exist.
  /usr/lib/ocean/ocean-update-status (runs as the user, refuses root) prints
  JSON: last full upgrade from /var/log/pacman.log, new updates from
  checkupdates (pacman-contrib, private copy of the package lists, no password),
  cached 30 minutes (--now to force). Installing stays with Ocean Store
  (plasma-discover --mode update). The card itself needs the custom Ocean menu
  (owner deciding on the card); until then this is a backend only.
- tests/test_update.py (6 checks, fake checkupdates and pacman.log) added to CI.

### 2026-12-19: Chat button (Ocean AI)
- Owner asked for AI chat on the home screen that connects to ChatGPT or Claude,
  shown as an icon called "Chat" next to the tray. New Plasma widget
  org.ocean.assistant ("Chat"): a Chat button left of the tray icons in the
  default layout and all 10 Ocean Look layouts; clicking it opens a chat popup.
  Dropped on the desktop it shows the chat box itself.
- Answers come from Claude (Anthropic Messages API), ChatGPT (OpenAI Responses
  API) or local Ollama, picked with buttons in the popup. Helper
  /usr/lib/ocean/ocean-ai-ask (Python stdlib, refuses root) does the request;
  the widget passes it base64 text only, so typed text never reaches the shell.
  The AI gets text only: no commands, files or admin rights.
- Ocean AI Settings (/usr/bin/ocean-ai-settings, PyQt6, refuses root): paste
  your own Claude/OpenAI key, choose models, test. Keys are kept in
  ~/.config/ocean-ai/keys.json (mode 600, folder 700). Defaults:
  claude-sonnet-5-5, gpt-6-luna (model id taken from OpenAI's models page,
  not yet tried with a real key), hermes3:8b (falls back to any downloaded model).
- Official Claude / ChatGPT / Ollama logos for the provider buttons from
  @lobehub/icons-static-svg (MIT) via tools/icons/make_ai_provider_icons.py.
- plasma5support added to packages (the widget runs its helper through it).
- tests/test_ai.py (12 checks, fake local server, no internet) added to CI.

### 2026-12-19: Older hardware
- Older NVIDIA cards (GTX 10 / 900 / 700 series and earlier) used to get no
  graphics driver: nvidia-utils blacklists nouveau and nvidia-open only drives
  GTX 16 / RTX 20 and newer. Now /etc/modprobe.d/nvidia-utils.conf overrides that
  blacklist and /usr/lib/ocean/nouveau-if-older-nvidia (via an `install nouveau`
  rule, also in the initramfs) loads nouveau only when no NVIDIA GPU with PCI id
  0x1e00 or above is present. nouveau gives a working screen, not full speed.
- Added printing and scanning drivers (gutenprint, foomatic-db, hplip, ipp-usb,
  sane, sane-airscan, Skanpage), fingerprint login (fprintd), and video decoding
  for older Intel graphics (libva-intel-driver).
- tests/test_hardware.py (5 checks) added to CI.

### 2026-12-19: Brave is the main browser
- Owner does not want Firefox. Brave (brave-bin from the AUR, a repackage of
  Brave's official Linux build) is built by build.sh and set as the default for
  web links and HTML files (/etc/xdg/mimeapps.list). The dock's Internet button
  and every Ocean Look layout open it through ocean-internet.desktop.
- Firefox removed from the ISO (still in Ocean Store). Chromium stays: the AI
  web apps use it.
- Pending owner's pick on the browser card (Brave recommended; Vivaldi,
  Chrome, Chromium offered).

### 2026-12-19: Ocean Helper and Ocean app names
- **Ocean Helper** (/usr/bin/ocean-helper, PyQt6, runs as the user, never root):
  opens when a Windows installer (.exe/.msi) is double-clicked (default handler
  in /etc/xdg/mimeapps.list). It matches the file name against
  /usr/share/ocean/helper/windows-apps.json (50 common apps) and offers the app
  Ocean OS already has, a search in Ocean Store, the web version, or "Try the
  Windows version with Wine" behind a confirmation whose default is Cancel.
  It never installs anything by itself. Adobe entries say plainly that Adobe
  apps do not run on Linux.
- Built-in apps renamed in the menu: Ocean Files, Ocean Settings, Ocean Store,
  Ocean Terminal, Ocean Connect, Ocean Screenshot, Ocean Text Editor, Ocean
  Calculator, Ocean System Monitor. Done by /usr/lib/ocean/ocean-brand-apps,
  re-applied by a pacman hook after updates.
- Polar browser: not included. It is Mac and Windows only (polarbrowser.com/about,
  checked 2026-12-19). Firefox stays the default browser; Ocean Helper points
  Polar installers to Firefox.
- tests/test_helper.py (7 checks) added to CI. The Ocean Helper window has not
  been drawn on a screen yet (no display in the build container).

### 2026-12-19: Zorin OS Pro feature gap closed (apps and layouts)
- Compared against zorin.com/a/pro and the Zorin OS 18 release notes.
- Added: libreoffice-fresh (opens Word/Excel/PowerPoint files), Wine with
  wine-mono, wine-gecko and winetricks (many Windows apps run, not all),
  kdeconnect (phone link), deskflow (one mouse and keyboard for several PCs),
  krdp (remote login), xournalpp (handwritten notes), keepassxc (passwords),
  librecad (2D CAD), vym (mind maps), foliate (e-books), akregator (news feeds),
  kmymoney (accounts), merkuro (calendar and to-do), plasma-camera, blanket
  (focus sounds).
- firewalld public zone now allows the kdeconnect service so phones can find
  the PC; pairing is still manual.
- Ocean Look: 5 new layouts (Shelf like ChromeOS, Sidebar like Ubuntu, Compact,
  Touch, Pantheon like elementary OS), 10 in total. Layout pictures are now
  drawn by tools/look/make_previews.py.
- Not added: wireless screen casting (gnome-network-displays is AUR-only),
  OneDrive in the file manager (kio-onedrive is still in KDE incubation), a
  Windows-installer helper like Zorin's, a Pomodoro timer.
- tests/test_desktop.py: 8 checks.

### 2026-12-19: Clean desktop and 3D Apps button
- New users get an empty desktop: removed /etc/skel/Desktop/ocean-ai-setup.desktop
  (AI Setup stays in the app menu). The live USB keeps its "Install Ocean OS" icon.
- Default layout (and the Ocean Look "dock" layout): a tilted 3D
  **Apps** button (`ocean-apps`, the Ocean logo leaned back in perspective, no
  shadow, made by tools/icons/make_tilted_apps_icon.py)
  sits alone in the bottom-left corner. A see-through column on the left edge,
  centered top to bottom, holds Home (ocean-home.desktop, opens Dolphin), Internet
  (ocean-internet.desktop, opens Firefox) and the Plasma Trash widget (shows
  empty/full, accepts dropped files), with open apps between them, all drawn
  with the owner's 3D icons.
  Tray and clock moved to a small panel at the top right.
- New Plasma styles **ocean-dark** / **ocean-light**: see-through panel
  background with empty shadow elements, everything else from Breeze. Set as
  the default style and by Ocean Look when switching dark/light.
- tests/test_desktop.py (6 static checks), added to CI. CI now installs Pillow
  and cairosvg for the icon checks.

### 2026-12-19: Ocean icons (third version)
- The default **Ocean** (dark) and **Ocean-Light** icon themes are now built
  from Colloid by Vince Liuice (GPL-3.0, pinned commit ceac660), a full
  professional set of about 10,000 icons, with gold Ocean folders (#d1a64c).
  The licence ships in /usr/share/licenses/ocean-icons.
- Replaces the two hand-drawn sets (teal/sand, then silver/gold), which the
  owner rejected.
- Build: `tools/icons/build_ocean_icons.py` (copies and recolours SVG data;
  does not run Colloid's installer). Preview: `tools/icons/preview_pro.py`.
  Checks: `tests/test_icons.py`.
- Added the owner's 19 3D icons (black glass, silver rim, gold symbol):
  folder, home, documents, downloads, music, pictures, videos, trash, files,
  terminal, settings, software, text editor, calculator, screenshot, web
  browser, Ocean Look, Ocean Shift, AI Setup. Backgrounds cut out to a clean
  rounded-square mask (`tools/icons/cut_3d_icons.py`), installed at 16-512 px
  ahead of Colloid (`tools/icons/add_3d_icons.py`); masters in tools/icons/3d.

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
