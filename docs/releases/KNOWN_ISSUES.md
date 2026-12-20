# Known issues

1. **No ISO has been built or booted yet.** Everything is untested at runtime.
2. **F6** is a global shortcut for Ocean Shift. Inside browsers and Dolphin,
   F6 normally moves to the address bar; the global shortcut wins. If F6 was
   already used by another global shortcut, Ocean Shift uses Meta+F6 instead.
   Change it in System Settings > Keyboard > Shortcuts.
3. Some PC firmware ignores the UEFI "BootNext" one-time setting. Ocean Shift
   detects a firmware that refuses the value, but not one that accepts it and
   boots the default anyway. Workaround: the firmware boot menu key.
4. On Btrfs, GRUB cannot save its state, so one-time GRUB choices (Safe mode,
   BIOS systems) are cleared by `ocean-shift-clear-once.service` after boot.
   If Ocean OS fails to finish booting, the choice repeats until cleared.
5. NVIDIA: only RTX 20 / GTX 16 series and newer (open kernel modules).
6. Encrypted installs use LUKS1 (see docs/internal/security/SECURITY_AUDIT.md S3).
7. The SDDM login screen runs on Wayland (experimental upstream).
8. `/etc/pacman.conf` is shipped by Ocean; pacman updates may leave a
   `.pacnew` file to merge.
9. The Ocean Look and Ocean Shift windows have never been drawn on a screen.
10. Web-app AI entries need the user's own accounts and subscriptions.
11. The see-through dock and the top-right tray/clock have not been seen on a running Plasma. Panels cannot physically tilt, so the 3D tilt is drawn into the Apps icon. Open apps still appear on the dock while they run.
12. Windows apps run through Wine: many work, many do not (for example modern Adobe apps and games with anti-cheat). No wireless screen casting or OneDrive in the file manager yet.
13. Older NVIDIA cards (before GTX 16 / RTX 20) run on the open nouveau driver: the screen works but 3D and games are slow. Some older Broadcom Wi-Fi chips (needing the 'wl' driver) are not supported out of the box. 32-bit-only PCs cannot run Ocean OS.
14. Chat (the AI button in the top bar) needs your own Claude or OpenAI key for those two; their companies bill your account. Local AI is free but needs a model downloaded in AI Setup and is slower on older PCs. The chat popup opens under the button and cannot be dragged; drag the Chat widget onto the desktop for a box you can place anywhere. Not yet tried on a running system.
15. Ocean Welcome saves your top apps and the order of menu sections, but the standard KDE app menu can't show them yet: that needs the planned Ocean menu. It does already show or hide Pro and 18+ apps, set light or dark and your accent, and open Ocean Connect to pair a phone. CapCut is the web version (there is no Linux app). iPhone testing runs online through Appetize, because Apple's simulator only runs on a Mac. DaVinci Resolve and Ventoy are not included (license / not in Arch's official software); Ocean opens their download pages. Waveform, LosslessCut, GitHub Desktop and Android Studio download from Flathub the first time you open them, so they need internet. Docker is installed but switched off.
16. Some apps have no Linux version: WinRAR (Ocean Archive opens and makes 7z/zip and opens RAR files), FL Studio (can be tried through Ocean Helper/Wine, not guaranteed), Figma, CapCut, Suno, Kling, Google Flow, Kimi and Bolt (web versions). Ocean App Builder is Bolt's website in its own window: it shows Bolt's own name inside and needs your Bolt account. LTX Desktop can only make videos on this computer with an NVIDIA card with 24 GB or more of video memory.
17. Ocean Keys reminds you to change keys and stores new ones, but each service's website still has to create and delete the actual key. Developer Mode's Docker-without-sudo option gives that account admin-level power; it warns before turning on.
18. Pro Wave is early (alpha) software from a small open-source project: keep backups of your songs. It downloads from the project's GitHub page once the computer is online; the download is checked against the project's published checksum only when the project publishes one.
19. The website links in the installer and system info still point to a placeholder (example.com) until Ocean OS has its own website.
20. Ocean Studio Settings: the Studio section order is saved as a personal menu layout and has not yet been seen in the real Plasma menu. Very low audio latency (Ultra, Extreme) can crackle on slower computers or without an audio interface; pick a safer setting if it does. REAPER and Bitwig Studio are paid apps (trial or demo until you buy them).
