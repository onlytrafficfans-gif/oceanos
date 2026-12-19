#!/usr/bin/env python3
"""Put the owner's 3D icons (tools/icons/3d/*.png, cut out by cut_3d_icons.py)
into the Ocean and Ocean-Light themes, ahead of Colloid, at every size."""
import configparser, os, shutil
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "tools/icons/3d")
ICONS = os.path.join(ROOT, "profile/airootfs/usr/share/icons")
FIXED = [16, 22, 24, 32, 48, 64, 96, 128, 256]
SCALABLE = 512

MAP = {  # source image -> (context, icon names it answers to)
    "settings": ("apps", ["preferences-system", "systemsettings", "org.kde.systemsettings"]),
    "software": ("apps", ["org.kde.discover", "plasmadiscover", "system-software-install"]),
    "ai-setup": ("apps", ["ocean-ai-setup"]),
    "ocean-shift": ("apps", ["ocean-shift"]),
    "ocean-look": ("apps", ["ocean-look"]),
    "screenshot": ("apps", ["org.kde.spectacle", "spectacle", "applets-screenshooter"]),
    "text-editor": ("apps", ["accessories-text-editor", "org.kde.kate", "kate"]),
    "files": ("apps", ["system-file-manager", "org.kde.dolphin", "dolphin"]),
    "calculator": ("apps", ["accessories-calculator", "org.kde.kcalc", "kcalc"]),
    "terminal": ("apps", ["utilities-terminal", "org.kde.konsole", "konsole"]),
    "web-browser": ("apps", ["web-browser", "internet-web-browser", "applications-internet"]),
    "folder": ("places", ["folder", "folder-open", "inode-directory"]),
    "home": ("places", ["user-home", "folder-home"]),
    "documents": ("places", ["folder-documents"]),
    "downloads": ("places", ["folder-download", "folder-downloads"]),
    "music": ("places", ["folder-music", "folder-sound"]),
    "pictures": ("places", ["folder-pictures", "folder-images"]),
    "videos": ("places", ["folder-videos", "folder-video"]),
    "trash": ("places", ["user-trash", "user-trash-full"]),
}
CONTEXT = {"apps": "Applications", "places": "Places"}


def section(d, ctx, size, scalable):
    s = f"[{d}]\nContext={CONTEXT[ctx]}\nSize={size}\n"
    return s + ("MinSize=8\nMaxSize=1024\nType=Scalable\n\n" if scalable else "Type=Fixed\n\n")


def main():
    light, dark = os.path.join(ICONS, "Ocean-Light"), os.path.join(ICONS, "Ocean")
    base = os.path.join(light, "ocean3d")
    shutil.rmtree(base, ignore_errors=True)
    dirs, sections = [], ""
    for ctx in ("apps", "places"):
        for size in FIXED + ["scalable"]:
            d = f"ocean3d/{ctx}/{size}"
            dirs.append(d)
            sections += section(d, ctx, SCALABLE if size == "scalable" else size, size == "scalable")
            os.makedirs(os.path.join(light, d), exist_ok=True)
    for src, (ctx, names) in MAP.items():
        master = Image.open(os.path.join(SRC, src + ".png")).convert("RGBA")
        for size in FIXED + ["scalable"]:
            px = SCALABLE if size == "scalable" else size
            img = master.resize((px, px), Image.LANCZOS)
            first = os.path.join(light, f"ocean3d/{ctx}/{size}", names[0] + ".png")
            img.save(first, optimize=True)
            for n in names[1:]:
                os.symlink(names[0] + ".png", os.path.join(light, f"ocean3d/{ctx}/{size}", n + ".png"))
    # Dark theme shares the same files.
    link = os.path.join(dark, "ocean3d")
    if os.path.lexists(link):
        os.unlink(link) if os.path.islink(link) else shutil.rmtree(link)
    os.symlink("../Ocean-Light/ocean3d", link)
    for t in (light, dark):
        p = os.path.join(t, "index.theme")
        with open(p) as f:
            text = f.read()
        head, _, rest = text.partition("[Icon Theme]")
        # strip an earlier ocean3d insertion
        lines = []
        for ln in rest.splitlines():
            if ln.startswith("Directories="):
                old = [x for x in ln[12:].split(",") if not x.startswith("ocean3d/")]
                ln = "Directories=" + ",".join(dirs + old)    # ours first: they win ties
            lines.append(ln)
        body = "\n".join(lines)
        cut = body.find("\n[ocean3d/")
        if cut != -1:
            nxt = body.find("\n[", body.rfind("\n[ocean3d/") + 1)
            body = body[:cut] + (body[nxt:] if nxt != -1 else "\n")
        first_section = body.find("\n[", 1)
        body = body[:first_section] + "\n\n" + sections.rstrip("\n") + body[first_section:]
        with open(p, "w") as f:
            f.write(head + "[Icon Theme]" + body)
    print(f"added {len(MAP)} 3D icons ({sum(len(v[1]) for v in MAP.values())} names) at {len(FIXED) + 1} sizes")


if __name__ == "__main__":
    main()
