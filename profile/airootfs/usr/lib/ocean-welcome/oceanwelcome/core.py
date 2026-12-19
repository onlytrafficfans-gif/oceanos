"""Ocean Welcome core: turns the first-login answers into a personal setup.

No GUI code here, so it can be tested without a screen. Nothing here needs
root: everything is written inside the user's own home folder.
"""
import configparser
import json
import os
from pathlib import Path

HOME = Path(os.environ.get("HOME", "~")).expanduser()
CONFIG_FILE = HOME / ".config" / "ocean" / "welcome.json"
USER_APPS = HOME / ".local" / "share" / "applications"
SYSTEM_APPS = [Path(p) for p in os.environ.get(
    "OCEAN_APP_DIRS", "/usr/share/applications").split(":")]
OVERRIDE_MARK = "X-Ocean-Welcome-Override"

# Each app is a list of possible .desktop names; the first one installed wins.
APPS = {
    "krita": ["org.kde.krita"], "gimp": ["gimp"], "inkscape": ["org.inkscape.Inkscape"],
    "kdenlive": ["org.kde.kdenlive"], "capcut": ["ocean-web-capcut"],
    "obs": ["com.obsproject.Studio"], "darktable": ["org.darktable.darktable"],
    "blender": ["blender"], "godot": ["org.godotengine.Godot", "godot"],
    "ardour": ["ardour9", "ardour8", "ardour"], "audacity": ["audacity"],
    "waveform": ["ocean-get-waveform"],
    "calc": ["libreoffice-calc"], "writer": ["libreoffice-writer"],
    "impress": ["libreoffice-impress"], "calendar": ["org.kde.merkuro.calendar"],
    "keepass": ["org.keepassxc.KeePassXC"], "xournal": ["com.github.xournalpp.xournalpp"],
    "foliate": ["com.github.johnfactotum.Foliate"],
    "vscode": ["code-oss", "code"], "terminal": ["org.kde.konsole"],
    "github-desktop": ["ocean-get-github-desktop"], "supabase": ["ocean-web-supabase"],
    "android": ["ocean-get-android-studio"], "iphone": ["ocean-web-iphonetest"],
    "steam": ["steam"], "helper": ["ocean-helper"],
    "files": ["org.kde.dolphin"], "browser": ["brave-browser", "ocean-internet"],
    "claude": ["ocean-ai-claude"], "chatgpt": ["ocean-ai-chatgpt"],
    "gemini": ["ocean-ai-gemini"], "grok": ["ocean-ai-grok"], "manus": ["ocean-ai-manus"],
    "muse": ["ocean-ai-muse"], "metaai": ["ocean-ai-metaai"],
    "perplexity": ["ocean-ai-perplexity"], "kimi": ["ocean-ai-kimi"], "perchance": ["ocean-ai-perchance"],
}

# (key, label, menu section, apps) - same six roles as the preview.
ROLES = [
    ("artist", "Artist or creator", "studio", ["krita", "gimp", "inkscape", "kdenlive", "capcut"]),
    ("business", "Business owner", "work", ["calc", "writer", "calendar", "chatgpt"]),
    ("pro", "Office professional", "work", ["writer", "impress", "calendar", "keepass"]),
    ("student", "Student", "work", ["writer", "xournal", "foliate", "calendar"]),
    ("dev", "AI or app developer", "dev",
     ["vscode", "terminal", "github-desktop", "supabase", "android", "iphone", "claude"]),
    ("gamer", "Gamer", "play", ["steam", "obs", "helper"]),
]
MAKES = [
    ("video", "Videos", "studio", ["kdenlive", "capcut", "obs"]),
    ("music", "Music", "studio", ["waveform", "ardour", "audacity"]),
    ("photo", "Photos and art", "studio", ["krita", "gimp", "darktable"]),
    ("three", "3D and games", "studio", ["blender", "godot"]),
    ("apps", "Apps and websites", "dev", ["vscode", "github-desktop", "supabase"]),
    ("docs", "Documents and slides", "work", ["writer", "impress"]),
]
AIS = [("claude", "Claude"), ("chatgpt", "ChatGPT"), ("gemini", "Gemini"),
       ("grok", "Grok"), ("perplexity", "Perplexity"), ("manus", "Manus"),
       ("muse", "Muse"), ("metaai", "Meta AI"), ("kimi", "Kimi")]
SECTIONS = ["ai", "studio", "work", "dev", "social", "money", "play", "sys"]
# "studio" = video + music/audio + photo/design + 3D (one section, layered inside); "dev" = Developer
MAX_PINS = 12

DEFAULTS = {"roles": [], "make": [], "ai": [], "adult": False, "phone": "later",
            "mode": "dark", "accent": "#14b8a6", "edition": "pro", "done": False}


def find_desktop(key, dirs=None):
    """Return the installed .desktop id for an app key, or None."""
    for name in APPS.get(key, []):
        for d in (dirs or SYSTEM_APPS):
            if (d / f"{name}.desktop").exists():
                return name
    return None


def pins_for(answers, dirs=None):
    """Files and browser first, then apps from the answers, no repeats."""
    want = ["files", "browser"]
    for key, _l, _s, apps in ROLES:
        if key in answers.get("roles", []):
            want += apps
    for key, _l, _s, apps in MAKES:
        if key in answers.get("make", []):
            want += apps
    want += [a for a in answers.get("ai", [])]
    out = []
    for key in want:
        if key in ("capcut", "github-desktop", "supabase", "android", "iphone") \
                and answers.get("edition") == "core":
            continue
        did = find_desktop(key, dirs)
        if did and did not in out:
            out.append(did)
    return out[:MAX_PINS]


def section_order(answers):
    first = []
    for table, picked in ((ROLES, answers.get("roles", [])), (MAKES, answers.get("make", []))):
        for key, _l, sec, _a in table:
            if key in picked and sec not in first:
                first.append(sec)
    if answers.get("ai"):
        first.insert(0, "ai")
    return first + [s for s in SECTIONS if s not in first]


def _read_desktop(path):
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.optionxform = str
    cp.read(path, encoding="utf-8")
    return cp


def should_show(categories, answers):
    cats = set(c for c in categories.split(";") if c)
    if "X-Ocean-Adult" in cats and not answers.get("adult"):
        return False
    if "X-Ocean-Pro" in cats and answers.get("edition") == "core":
        return False
    return True


def apply_visibility(answers, dirs=None, user_dir=None):
    """Show or hide Pro and 18+ apps for this user only.

    Writes a copy of the launcher in ~/.local/share/applications when the
    user's choice differs from the system default; removes our copy when it
    matches again. Copies made by anyone else are never touched.
    Returns {desktop_id: shown}.
    """
    user_dir = Path(user_dir or USER_APPS)
    result = {}
    for d in (dirs or SYSTEM_APPS):
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.desktop")):
            cp = _read_desktop(f)
            if not cp.has_section("Desktop Entry"):
                continue
            e = cp["Desktop Entry"]
            cats = e.get("Categories", "")
            if "X-Ocean-Pro" not in cats and "X-Ocean-Adult" not in cats:
                continue
            show = should_show(cats, answers)
            default_shown = e.get("NoDisplay", "false").lower() != "true"
            target = user_dir / f.name
            ours = target.exists() and OVERRIDE_MARK in target.read_text(errors="ignore")
            if show == default_shown:
                if ours:
                    target.unlink()
            elif not target.exists() or ours:
                e["NoDisplay"] = "false" if show else "true"
                e[OVERRIDE_MARK] = "true"
                user_dir.mkdir(parents=True, exist_ok=True)
                with open(target, "w", encoding="utf-8") as out:
                    cp.write(out, space_around_delimiters=False)
            result[f.stem] = show
    return result


def load(path=None):
    path = Path(path or CONFIG_FILE)
    data = dict(DEFAULTS)
    try:
        data.update(json.loads(path.read_text()))
    except (OSError, ValueError):
        pass
    return data


def save(answers, path=None, dirs=None):
    """Store answers plus the pins and section order the menu should use."""
    path = Path(path or CONFIG_FILE)
    data = dict(DEFAULTS)
    data.update(answers)
    data["pins"] = pins_for(data, dirs)
    data["sections"] = section_order(data)
    data["done"] = True
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2))
    os.replace(tmp, path)
    return data
