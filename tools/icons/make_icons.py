#!/usr/bin/env python3
"""Generate the Ocean icon theme (SVG) into the archiso profile.

Ocean-Base holds the Ocean-drawn icons. "Ocean" (dark) and "Ocean-Light"
inherit Ocean-Base first, then Papirus for every icon Ocean does not draw.
Brand icons of third-party apps (Firefox, Blender, Steam...) are never
redrawn: they stay their makers' own.

Run: python3 tools/icons/make_icons.py
"""
import math
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ICONS = os.path.join(ROOT, "profile/airootfs/usr/share/icons")

# Look: brushed silver and gold, minimal line glyphs on graphite (round 2,
# 2026-12-19, the person asked for "metallic silver and gold" in a clean,
# Tesla-like minimal style). Ocean's gold matches the gold logo.
METALS = """<linearGradient id="ag" gradientUnits="userSpaceOnUse" x1="10" y1="8" x2="54" y2="58">
<stop offset="0" stop-color="#fdfdfe"/><stop offset=".28" stop-color="#c3c9d1"/><stop offset=".5" stop-color="#868d97"/>
<stop offset=".72" stop-color="#eef1f4"/><stop offset="1" stop-color="#979ea8"/></linearGradient>
<linearGradient id="au" gradientUnits="userSpaceOnUse" x1="10" y1="8" x2="54" y2="58">
<stop offset="0" stop-color="#fff4c8"/><stop offset=".3" stop-color="#e6bb5f"/><stop offset=".55" stop-color="#a27327"/>
<stop offset=".76" stop-color="#f7da91"/><stop offset="1" stop-color="#b6862e"/></linearGradient>"""
AG, AU = "url(#ag)", "url(#au)"

APP_BASE = f"""<defs>{METALS}
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22262b"/><stop offset="1" stop-color="#060708"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<rect x="4" y="4" width="56" height="56" rx="15" fill="url(#bg)"/>
<rect x="4" y="4" width="56" height="56" rx="15" fill="url(#sheen)"/>
<rect x="4.6" y="4.6" width="54.8" height="54.8" rx="14.4" fill="none" stroke="{AG}" stroke-width="1.2"/>"""


def L(d, metal=AU, w=2.6, extra=""):
    return (f'<path d="{d}" fill="none" stroke="{metal}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"{extra}/>')


def C(cx, cy, r, metal=AU, w=2.6):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{metal}" stroke-width="{w}"/>'


def gear(cx, cy, r_out, r_in, teeth):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4) - math.pi / 2
        r = r_out if (i % 4) in (1, 2) else r_in
        pts.append(f"{cx + r * math.cos(a):.2f},{cy + r * math.sin(a):.2f}")
    return "M" + " L".join(pts) + "Z"


PAGE = "M21 14h15l8 8v26H21z"
APPS = {
    "files": (L("M16 21h10l3 3.5h19v20H16z", AG) + L("M16 29h32", AU), ["system-file-manager", "org.kde.dolphin", "dolphin"]),
    "terminal": (L("M18 23l7 7-7 7", AU, 3) + L("M30 39h14", AG, 3), ["utilities-terminal", "org.kde.konsole", "konsole"]),
    "settings": (L(gear(32, 32, 15, 11.5, 8), AU, 2.4) + C(32, 32, 5, AG, 2.4),
                 ["preferences-system", "systemsettings", "org.kde.systemsettings"]),
    "store": (L("M17 24h30l-3 22H20z", AG) + L("M25.5 24v-3a6.5 6.5 0 0 1 13 0v3", AG) + L("M32 29.5v10M27.5 35.5l4.5 4.5 4.5-4.5", AU),
              ["org.kde.discover", "plasmadiscover", "system-software-install"]),
    "editor": (L(PAGE, AG) + L("M36 14v8h8", AG) + L("M25.5 29h11M25.5 34.5h7", AU) + L("M45 34l-9.5 9.5-1.2 4 4-1.2 9.5-9.5z", AU, 2.2),
               ["accessories-text-editor", "org.kde.kate", "kate"]),
    "calculator": (L("M19 13h26v38H19z", AG) + L("M24 19h16v6H24z", AU, 2.2) + L("M24.5 34.5h6M27.5 31.5v6M34 34.5h6M24.5 43.5h6M34 42h6M34 45h6", AU, 2.2),
                   ["accessories-calculator", "org.kde.kcalc", "kcalc"]),
    "monitor": (L("M13 32h8l3.5-9 6 18 4.5-13 3.5 4H51", AU, 2.8) + L("M14 46h36", AG, 2), ["utilities-system-monitor", "org.kde.plasma-systemmonitor"]),
    "images": (L("M13 17h38v30H13z", AG) + L("M14 44l11-12 8 8 5-5 12 10", AU) + C(41, 25.5, 3.5, AU, 2.4),
               ["org.kde.gwenview", "gwenview", "image-viewer"]),
    "documents": (L(PAGE, AG) + L("M36 14v8h8", AG) + L("M25.5 27h9M25.5 32h6", AG, 2.2) + C(37, 37, 6, AU, 2.6) + L("M41.5 41.5l5 5", AU, 3),
                  ["org.kde.okular", "okular", "document-viewer"]),
    "screenshot": (L("M14 22v-7h7M43 15h7v7M50 42v7h-7M21 49h-7v-7", AG, 2.8) + C(32, 32, 7.5, AU, 2.6) + '<circle cx="32" cy="32" r="2.2" fill="url(#au)"/>',
                   ["org.kde.spectacle", "spectacle", "applets-screenshooter"]),
    "archive": (L("M15 16h34v8H15zM17.5 24v24h29V24", AG) + L("M32 26v3M32 32v3M32 38v3", AU, 2.4) + L("M29 44h6", AU, 2.6),
                ["org.kde.ark", "ark", "utilities-file-archiver"]),
    "ocean-look": (C(26.5, 27, 9.5, AU, 2.4) + C(37.5, 27, 9.5, AG, 2.4) + C(32, 37, 9.5, AU, 2.4), ["ocean-look"]),
    "ocean-shift": (L("M18.5 28A14 14 0 0 1 44 21.5", AU, 3) + '<path d="M46 14l-.6 9.2-8.6-3z" fill="url(#au)"/>'
                    + L("M45.5 36A14 14 0 0 1 20 42.5", AG, 3) + '<path d="M18 50l.6-9.2 8.6 3z" fill="url(#ag)"/>',
                    ["ocean-shift"]),
}

# ------------------------------------------------------------------ folders
# Gold back panel, brushed-silver front, emblem engraved in graphite.
FOLDER = f"""<defs>{METALS}
<linearGradient id="brush" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".15"/></linearGradient>
</defs>
<path d="M6 15a4 4 0 0 1 4-4h14l5 5h25a4 4 0 0 1 4 4v30a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z" fill="{AU}"/>
<path d="M6 24a4 4 0 0 1 4-4h44a4 4 0 0 1 4 4v26a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z" fill="{AG}"/>
<path d="M6 24a4 4 0 0 1 4-4h44a4 4 0 0 1 4 4v26a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z" fill="url(#brush)"/>
<path d="M10 20.6h44" stroke="#fff" stroke-opacity=".8" stroke-width="1"/>"""
INK = "#24282d"
E = f'fill="none" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.4"'
EMBLEMS = {
    "folder": ("", ["folder", "folder-open", "inode-directory"]),
    "home": (f'<path d="M25 37l7-6.5 7 6.5M27 35.5V43h10v-7.5" {E}/>', ["user-home", "folder-home"]),
    "desktop": (f'<rect x="23.5" y="29" width="17" height="10.5" rx="1.5" {E}/><path d="M28.5 43.5h7" {E}/>', ["user-desktop", "folder-desktop"]),
    "documents": (f'<path d="M27 28.5h7l4 4V44H27zM30 36h5M30 40h5" {E}/>', ["folder-documents"]),
    "download": (f'<path d="M32 28.5v10M27.5 34.5l4.5 4.5 4.5-4.5M26 43.5h12" {E}/>', ["folder-download", "folder-downloads"]),
    "music": (f'<circle cx="29.5" cy="40.5" r="3" {E}/><path d="M32.5 40.5v-12c3 .6 5.5 2.6 5.5 6" {E}/>', ["folder-music", "folder-sound"]),
    "pictures": (f'<path d="M24 43l5.5-6.5 4 4 3-3 4 5.5" {E}/><circle cx="37" cy="31.5" r="2.2" {E}/>', ["folder-pictures", "folder-images"]),
    "videos": (f'<path d="M29 30v12l10-6z" {E}/>', ["folder-videos", "folder-video"]),
    "templates": (f'<path d="M27 28.5h10v15H27z" {E} stroke-dasharray="2.4 2.4"/>', ["folder-templates"]),
    "public": (f'<circle cx="28" cy="32" r="2.6" {E}/><circle cx="36" cy="32" r="2.6" {E}/><path d="M23.5 42.5a4.5 4.5 0 0 1 9 0M31.5 42.5a4.5 4.5 0 0 1 9 0" {E}/>',
               ["folder-publicshare", "folder-public"]),
}

TRASH_BODY = f"""<defs>{METALS}</defs>
<path d="M18 22h28l-2.6 27a3.5 3.5 0 0 1-3.5 3.2H24.1a3.5 3.5 0 0 1-3.5-3.2z" fill="{AG}"/>
<path d="M27 28v17M32 28v17M37 28v17" stroke="{INK}" stroke-opacity=".55" stroke-width="2" stroke-linecap="round"/>"""
TRASH = {
    "user-trash": TRASH_BODY + f'<rect x="15" y="16" width="34" height="5.5" rx="2.5" fill="{AU}"/>'
                               f'<rect x="27.5" y="11.5" width="9" height="5" rx="2" fill="none" stroke="{AU}" stroke-width="2"/>',
    "user-trash-full": TRASH_BODY + f'<path d="M22 21l3-9 7 3 5-6 5 8 2 4z" fill="#f4f5f7" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>'
                                    f'<g transform="rotate(-10 18 20)"><rect x="14" y="14" width="34" height="5.5" rx="2.5" fill="{AU}"/></g>',
}


def svg(body: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">\n{body}\n</svg>\n'


def write(theme_dir, ctx, name, content):
    d = os.path.join(theme_dir, "scalable", ctx)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name + ".svg"), "w") as f:
        f.write(content)


INDEX = """[Icon Theme]
Name={name}
Comment={comment}
Inherits={inherits}
{extra}Directories=scalable/apps,scalable/places

[scalable/apps]
Context=Applications
Size=64
MinSize=8
MaxSize=512
Type=Scalable

[scalable/places]
Context=Places
Size=64
MinSize=8
MaxSize=512
Type=Scalable
"""


def main():
    base = os.path.join(ICONS, "Ocean-Base")
    shutil.rmtree(base, ignore_errors=True)
    made = {}
    for key, (glyph, names) in APPS.items():
        for n in names:
            write(base, "apps", n, svg(APP_BASE + "\n" + glyph))
        made[key] = names[0]
    for key, (glyph, names) in EMBLEMS.items():
        for n in names:
            write(base, "places", n, svg(FOLDER + "\n" + glyph))
    for n, body in TRASH.items():
        write(base, "places", n, svg(body))
    with open(os.path.join(base, "index.theme"), "w") as f:
        f.write(INDEX.format(name="Ocean Base", comment="Icons drawn for Ocean OS (used by Ocean and Ocean-Light)",
                             inherits="hicolor", extra="Hidden=true\n"))
    for theme, parent, comment in (("Ocean", "Papirus-Dark,breeze-dark", "Ocean OS icons for dark mode"),
                                   ("Ocean-Light", "Papirus-Light,breeze", "Ocean OS icons for light mode")):
        d = os.path.join(ICONS, theme)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        with open(os.path.join(d, "index.theme"), "w") as f:
            # Ocean-Base comes first, so every Ocean-drawn icon wins over Papirus.
            f.write(INDEX.format(name=theme.replace("-", " "), comment=comment,
                                 inherits=f"Ocean-Base,{parent},hicolor", extra=""))
    n = sum(len(fs) for _, _, fs in os.walk(base)) - 1
    print(f"Ocean-Base: {n} icon files; themes Ocean, Ocean-Light")


if __name__ == "__main__":
    main()
