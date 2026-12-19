"""Ocean Studio settings: the logic behind the Ocean Studio Settings app.

Everything here changes only the current user's own files:
  * apps shown/hidden  -> ~/.local/share/applications/<id>.desktop copies
                          with NoDisplay=true, marked X-Ocean-Studio-Override
  * layer order/hiding -> ~/.config/menus/applications-merged/ocean-studio-user.menu
  * audio latency      -> ~/.config/pipewire/pipewire.conf.d/90-ocean-studio.conf
  * default apps       -> xdg-mime (~/.config/mimeapps.list)
  * settings           -> ~/.config/ocean/studio.json
Nothing needs a password except joining the 'realtime' group (done by the
fixed pkexec helper /usr/lib/ocean/ocean-dev-helper realtime-group on).
"""
import configparser
import json
import os
import resource
import shutil
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

HOME = Path(os.environ.get("HOME", "~")).expanduser()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", HOME / ".config"))
DATA = Path(os.environ.get("XDG_DATA_HOME", HOME / ".local/share"))
SYSTEM_APP_DIRS = [Path(p) / "applications" for p in
                   os.environ.get("XDG_DATA_DIRS", "/usr/local/share:/usr/share").split(":") if p]
SETTINGS = CONFIG / "ocean/studio.json"
USER_MENU = CONFIG / "menus/applications-merged/ocean-studio-user.menu"
PW_CONF = CONFIG / "pipewire/pipewire.conf.d/90-ocean-studio.conf"
MARK = "X-Ocean-Studio-Override"
OTHER_MARKS = ("X-Ocean-Welcome-Override",)   # Ocean's own copies we may also undo

# id, menu name (must match ocean-studio.menu), label
LAYERS = [
    ("video", "Video", "Video"),
    ("audio", "Music and audio", "Music & audio"),
    ("photo", "Photo and design", "Photo & design"),
    ("3d", "3D and animation", "3D & animation"),
    ("more", "More studio tools", "More studio tools"),
]
LAYER_IDS = [l[0] for l in LAYERS]

# name -> (quantum at 48 kHz, description). Latency = quantum / rate.
AUDIO_PRESETS = {
    "safe":     (1024, "Safe: no crackles, for mixing and older computers"),
    "balanced": (512, "Balanced: good for most recording"),
    "low":      (256, "Low latency: playing instruments live"),
    "ultra":    (128, "Ultra low: fast computer + audio interface"),
    "extreme":  (64, "Extreme: may crackle; pro interfaces only"),
}
RATES = (44100, 48000, 88200, 96000)

MIME_GROUPS = {
    "video": ["video/mp4", "video/x-matroska", "video/webm", "video/quicktime", "video/x-msvideo"],
    "audio": ["audio/mpeg", "audio/x-wav", "audio/flac", "audio/ogg", "audio/aac", "audio/mp4"],
    "image": ["image/png", "image/jpeg", "image/webp", "image/tiff", "image/gif"],
    "raw":   ["image/x-adobe-dng", "image/x-canon-cr2", "image/x-canon-cr3", "image/x-nikon-nef",
              "image/x-sony-arw", "image/x-fuji-raf"],
    "vector": ["image/svg+xml"],
    "midi":  ["audio/midi", "audio/x-midi"],
}
MIME_LABELS = {"video": "Video files", "audio": "Audio files", "image": "Pictures",
               "raw": "Camera RAW photos", "vector": "Vector drawings (SVG)", "midi": "MIDI files"}


# ---------------------------------------------------------------- settings
def load_settings(path=None):
    path = Path(path or SETTINGS)
    try:
        s = json.loads(path.read_text())
    except (OSError, ValueError):
        s = {}
    order = [l for l in s.get("order", []) if l in LAYER_IDS]
    order += [l for l in LAYER_IDS if l not in order]
    hidden = [l for l in s.get("hidden_layers", []) if l in LAYER_IDS]
    preset = s.get("audio_preset", "safe")
    rate = s.get("rate", 48000)
    return {"order": order, "hidden_layers": hidden,
            "audio_preset": preset if preset in AUDIO_PRESETS else "safe",
            "rate": rate if rate in RATES else 48000}


def save_settings(s, path=None):
    path = Path(path or SETTINGS)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(s, indent=2))
    os.replace(tmp, path)


# ---------------------------------------------------------------- apps
def _read_desktop(path):
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    try:
        cp.read(path, encoding="utf-8")
    except (configparser.Error, UnicodeDecodeError):
        return None
    return dict(cp["Desktop Entry"]) if cp.has_section("Desktop Entry") else None


def layer_of(categories):
    cats = set(c for c in categories.split(";") if c)
    if "Video" in cats:
        return "video"
    if "Audio" in cats:
        return "audio"
    if "3DGraphics" in cats:
        return "3d"
    if "Graphics" in cats:
        return "photo"
    if "AudioVideo" in cats:
        return "more"
    return None


def scan_apps(system_dirs=None, user_dir=None):
    """Studio apps -> list of dicts (id, name, layer, icon, visible, ours)."""
    system_dirs = system_dirs or SYSTEM_APP_DIRS
    user_dir = Path(user_dir or DATA / "applications")
    seen, out = set(), []
    for d in system_dirs:
        if not Path(d).is_dir():
            continue
        for f in sorted(Path(d).glob("*.desktop")):
            if f.name in seen:
                continue
            seen.add(f.name)
            e = _read_desktop(f)
            if not e or e.get("Type") != "Application" or e.get("Hidden") == "true":
                continue
            if e.get("NoDisplay") == "true":
                continue          # hidden by the system itself: not ours to show
            layer = layer_of(e.get("Categories", ""))
            if not layer:
                continue
            visible, ours = True, False
            u = user_dir / f.name
            if u.exists():
                ue = _read_desktop(u) or {}
                visible = ue.get("NoDisplay") != "true" and ue.get("Hidden") != "true"
                ours = any(ue.get(m) == "true" for m in (MARK,) + OTHER_MARKS)
            out.append({"id": f.name, "name": e.get("Name", f.stem), "layer": layer,
                        "icon": e.get("Icon", ""), "visible": visible, "ours": ours,
                        "source": str(f)})
    out.sort(key=lambda a: (LAYER_IDS.index(a["layer"]), a["name"].lower()))
    return out


def set_app_visible(app, visible, user_dir=None):
    """Hide: write a user copy with NoDisplay=true. Show: remove Ocean's copy.
    A copy the person made themselves is never deleted or overwritten."""
    user_dir = Path(user_dir or DATA / "applications")
    u = user_dir / app["id"]
    if u.exists():
        ue = _read_desktop(u) or {}
        if not any(ue.get(m) == "true" for m in (MARK,) + OTHER_MARKS):
            raise PermissionError(f"{u} is your own launcher copy; Ocean leaves it alone")
    if visible:
        if u.exists():
            u.unlink()
        return
    user_dir.mkdir(parents=True, exist_ok=True)
    lines = Path(app["source"]).read_text(encoding="utf-8").splitlines()
    out, in_main = [], False
    for line in lines:
        s = line.strip()
        if s.startswith("["):
            if in_main:
                out += ["NoDisplay=true", f"{MARK}=true"]
            in_main = s == "[Desktop Entry]"
        elif in_main and (s.startswith("NoDisplay=") or s.startswith(MARK + "=")):
            continue
        out.append(line)
    if in_main:
        out += ["NoDisplay=true", f"{MARK}=true"]
    tmp = u.with_suffix(".tmp")
    tmp.write_text("\n".join(out) + "\n", encoding="utf-8")
    os.replace(tmp, u)


# ---------------------------------------------------------------- menu
def menu_xml(order, hidden_layers):
    names = {l[0]: l[1] for l in LAYERS}
    parts = ['<!DOCTYPE Menu PUBLIC "-//freedesktop//DTD Menu 1.0//EN"'
             ' "http://www.freedesktop.org/standards/menu-spec/menu-1.0.dtd">',
             "<!-- Written by Ocean Studio Settings: your Studio layer order. -->",
             "<Menu>", "  <Name>Applications</Name>", "  <Menu>", "    <Name>Studio</Name>"]
    for lid in hidden_layers:
        parts += ["    <Menu>", f"      <Name>{escape(names[lid])}</Name>", "      <Deleted/>", "    </Menu>"]
    parts.append("    <Layout>")
    for lid in order:
        if lid not in hidden_layers:
            parts.append(f"      <Menuname>{escape(names[lid])}</Menuname>")
    parts += ['      <Merge type="menus"/>', '      <Merge type="files"/>', "    </Layout>",
              "  </Menu>", "</Menu>", ""]
    return "\n".join(parts)


def write_menu(order, hidden_layers, path=None):
    path = Path(path or USER_MENU)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(menu_xml(order, hidden_layers))


# ---------------------------------------------------------------- audio
def latency_ms(quantum, rate):
    return round(1000.0 * quantum / rate, 1)


def audio_conf(preset, rate):
    quantum = AUDIO_PRESETS[preset][0]
    if rate not in RATES:
        raise ValueError("unsupported sample rate")
    return ("# Written by Ocean Studio Settings (" + preset + "). Delete this file to go back to defaults.\n"
            "context.properties = {\n"
            f"    default.clock.rate          = {rate}\n"
            "    default.clock.allowed-rates = [ 44100 48000 88200 96000 ]\n"
            f"    default.clock.quantum       = {quantum}\n"
            "    default.clock.min-quantum   = 32\n"
            f"    default.clock.max-quantum   = {max(2048, quantum)}\n"
            "}\n")


def write_audio(preset, rate, path=None):
    path = Path(path or PW_CONF)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(audio_conf(preset, rate))


def live_audio_commands(preset, rate):
    """Apply now without restarting PipeWire (lasts until log out; the file
    above makes it permanent)."""
    q = AUDIO_PRESETS[preset][0]
    return [["pw-metadata", "-n", "settings", "0", "clock.force-rate", str(rate)],
            ["pw-metadata", "-n", "settings", "0", "clock.force-quantum", str(q)]]


def reset_audio(path=None):
    path = Path(path or PW_CONF)
    if path.exists():
        path.unlink()
    return [["pw-metadata", "-n", "settings", "0", "clock.force-rate", "0"],
            ["pw-metadata", "-n", "settings", "0", "clock.force-quantum", "0"]]


# ---------------------------------------------------------------- defaults
def apps_for_mime(mime_group, apps):
    """Installed studio apps that say they open this kind of file."""
    mimes = set(MIME_GROUPS[mime_group])
    out = []
    for a in apps:
        e = _read_desktop(a["source"]) or {}
        if mimes & set(m for m in e.get("MimeType", "").split(";") if m):
            out.append(a)
    return out


def default_commands(mime_group, desktop_id):
    return [["xdg-mime", "default", desktop_id] + MIME_GROUPS[mime_group]]


# ---------------------------------------------------------------- health
def _groups():
    try:
        import grp
        return {grp.getgrgid(g).gr_name for g in os.getgroups()}
    except (ImportError, KeyError):
        return set()


def _cmd_out(cmd):
    if not shutil.which(cmd[0]):
        return None
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def health(groups=None, rtprio=None, memlock=None, pipewire=None, profile=None, governor=None):
    """List of (key, ok, text, fix). Arguments only for tests; real values are read."""
    groups = _groups() if groups is None else set(groups)
    if rtprio is None:
        rtprio = resource.getrlimit(resource.RLIMIT_RTPRIO)[0]
    if memlock is None:
        memlock = resource.getrlimit(resource.RLIMIT_MEMLOCK)[0]
    if pipewire is None:
        pipewire = _cmd_out(["systemctl", "--user", "is-active", "pipewire"]) == "active"
    if profile is None:
        profile = _cmd_out(["powerprofilesctl", "get"]) or "unknown"
    if governor is None:
        try:
            governor = Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").read_text().strip()
        except OSError:
            governor = "unknown"
    unlimited = resource.RLIM_INFINITY
    rt_ok = "realtime" in groups
    out = [
        ("realtime", rt_ok,
         "You are in the 'realtime' group (needed for low-latency audio)" if rt_ok
         else "You are not in the 'realtime' group: low latency may crackle",
         None if rt_ok else "realtime-group"),
        ("rtprio", rtprio == unlimited or rtprio >= 90,
         f"Real-time priority allowed: {'unlimited' if rtprio == unlimited else rtprio}",
         None if (rtprio == unlimited or rtprio >= 90 or not rt_ok) else "relogin"),
        ("memlock", memlock == unlimited or memlock >= 256 * 1024 * 1024,
         "Memory locking: " + ("unlimited" if memlock == unlimited else f"{memlock // (1024 * 1024)} MB"),
         None if (memlock == unlimited or memlock >= 256 * 1024 * 1024 or not rt_ok) else "relogin"),
        ("pipewire", bool(pipewire),
         "PipeWire sound server is running" if pipewire else "PipeWire sound server is not running",
         None if pipewire else "restart-audio"),
        ("power", profile == "performance",
         f"Power mode: {profile}" + ("" if profile == "performance" else " (Performance gives steadier audio and rendering)"),
         None if profile in ("performance", "unknown") else "performance"),
    ]
    if governor != "unknown":
        out.append(("governor", True, f"CPU speed policy: {governor}", None))
    return out


FIX_COMMANDS = {
    "realtime-group": [["pkexec", "/usr/lib/ocean/ocean-dev-helper", "realtime-group", "on"]],
    "performance": [["powerprofilesctl", "set", "performance"]],
    "restart-audio": [["systemctl", "--user", "restart", "pipewire", "pipewire-pulse", "wireplumber"]],
    "relogin": [],
}
FIX_LABELS = {"realtime-group": "Join (asks for your password)", "performance": "Switch to Performance",
              "restart-audio": "Restart sound", "relogin": "Log out and in again"}
