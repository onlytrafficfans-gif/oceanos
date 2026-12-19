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

TEAL, TEAL_L, TEAL_D, SAND, FOAM = "#14b8a6", "#2dd4bf", "#0f766e", "#e8c08c", "#f0fdfa"

# ------------------------------------------------------------------ app tile
APP_BASE = f"""<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#11414e"/><stop offset="1" stop-color="#071d24"/></linearGradient>
<clipPath id="c"><rect x="4" y="4" width="56" height="56" rx="15"/></clipPath>
</defs>
<rect x="4" y="4" width="56" height="56" rx="15" fill="url(#bg)"/>
<g clip-path="url(#c)">
<path d="M4 50C16 44 26 56 38 50S56 45 60 48V60H4Z" fill="{TEAL}" opacity=".25"/>
<path d="M4 54C18 49 28 59 40 54S56 51 60 53V60H4Z" fill="{TEAL}" opacity=".4"/>
</g>
<rect x="4.5" y="4.5" width="55" height="55" rx="14.5" fill="none" stroke="{SAND}" stroke-opacity=".35"/>"""


def gear(cx, cy, r_out, r_in, teeth, hole):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4) - math.pi / 2
        r = r_out if (i % 4) in (1, 2) else r_in
        pts.append(f"{cx + r * math.cos(a):.2f},{cy + r * math.sin(a):.2f}")
    return (f'<polygon points="{" ".join(pts)}" fill="{SAND}" stroke="{SAND}" stroke-width="1.5" stroke-linejoin="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{hole}" fill="#0c3039"/>')


S = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
PAGE = f'<path d="M20 14h18l8 8v24a2 2 0 0 1-2 2H20a2 2 0 0 1-2-2V16a2 2 0 0 1 2-2z" fill="{FOAM}"/><path d="M38 14v8h8" fill="#bfe9e3"/>'

APPS = {
    "files": (f'<path d="M15 22a2.5 2.5 0 0 1 2.5-2.5h9l3 3h17a2.5 2.5 0 0 1 2.5 2.5v16a2.5 2.5 0 0 1-2.5 2.5h-29A2.5 2.5 0 0 1 15 41z" fill="{SAND}"/>'
              f'<path d="M15 27h34v14a2.5 2.5 0 0 1-2.5 2.5h-29A2.5 2.5 0 0 1 15 41z" fill="#f3d3a6"/>'
              f'<path d="M15 39c6-3 11 3 17 0s11-3 17 0" {S} stroke="{TEAL}" stroke-width="2.2"/>',
              ["system-file-manager", "org.kde.dolphin", "dolphin"]),
    "terminal": (f'<rect x="14" y="16" width="36" height="28" rx="5" fill="#04161b" stroke="{FOAM}" stroke-width="2.2"/>'
                 f'<path d="M21 25l5 4.5-5 4.5" {S} stroke="{TEAL_L}" stroke-width="3"/>'
                 f'<path d="M30 35h9" {S} stroke="{SAND}" stroke-width="3"/>',
                 ["utilities-terminal", "org.kde.konsole", "konsole"]),
    "settings": (gear(32, 30, 14, 10.5, 8, 4.8),
                 ["preferences-system", "systemsettings", "org.kde.systemsettings"]),
    "store": (f'<path d="M18 24h28l-2.4 19a2.5 2.5 0 0 1-2.5 2.2H22.9a2.5 2.5 0 0 1-2.5-2.2z" fill="{TEAL_L}"/>'
              f'<path d="M26 24v-2.5a6 6 0 0 1 12 0V24" {S} stroke="{FOAM}" stroke-width="2.6"/>'
              f'<path d="M32 29v9M28 34.5l4 4 4-4" {S} stroke="#073b3a" stroke-width="2.6"/>',
              ["org.kde.discover", "plasmadiscover", "system-software-install"]),
    "editor": (PAGE + "".join(f'<path d="M23 {y}h{w}" {S} stroke="{TEAL}" stroke-width="2.4"/>'
                              for y, w in ((28, 18), (33, 18), (38, 11)))
               + f'<path d="M44 33l-9 9-1.5 4.5 4.5-1.5 9-9z" fill="{SAND}" stroke="#7c5a2c" stroke-width="1"/>',
               ["accessories-text-editor", "org.kde.kate", "kate"]),
    "calculator": (f'<rect x="19" y="13" width="26" height="34" rx="4.5" fill="{FOAM}"/>'
                   f'<rect x="22.5" y="16.5" width="19" height="8" rx="2" fill="#0e4f5c"/>'
                   + "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{c}"/>'
                             for y in (30, 36.5, 43) for x, c in ((26, TEAL), (32, TEAL), (38, SAND))),
                   ["accessories-calculator", "org.kde.kcalc", "kcalc"]),
    "monitor": (f'<rect x="13" y="16" width="38" height="28" rx="5" fill="#04161b" stroke="{FOAM}" stroke-width="2.2"/>'
                f'<polyline points="17,31 24,31 27.5,23 32.5,38 36.5,27 39.5,31 47,31" {S} stroke="{TEAL_L}" stroke-width="3"/>',
                ["utilities-system-monitor", "org.kde.plasma-systemmonitor"]),
    "images": (f'<clipPath id="ph"><rect x="13" y="16" width="38" height="28" rx="5"/></clipPath>'
               f'<rect x="13" y="16" width="38" height="28" rx="5" fill="{FOAM}"/>'
               f'<g clip-path="url(#ph)"><path d="M11 46l12-14 8 8 6-6 16 13z" fill="{TEAL}"/>'
               f'<path d="M11 46c8-3 14 2 21-1s14-2 21 0v4H11z" fill="{SAND}"/></g>'
               f'<circle cx="41" cy="23.5" r="3.6" fill="{SAND}"/>',
               ["org.kde.gwenview", "gwenview", "image-viewer"]),
    "documents": (PAGE + "".join(f'<path d="M23 {y}h{w}" {S} stroke="{TEAL}" stroke-width="2.4"/>'
                                 for y, w in ((24, 12), (29, 18), (34, 9)))
                  + f'<circle cx="39" cy="38" r="6" fill="#0c3039" stroke="{SAND}" stroke-width="2.8"/>'
                  f'<path d="M43.5 42.5l4 4" {S} stroke="{SAND}" stroke-width="3.2"/>',
                  ["org.kde.okular", "okular", "document-viewer"]),
    "screenshot": ("".join(f'<path d="{d}" {S} stroke="{FOAM}" stroke-width="3"/>' for d in (
                       "M15 23v-5h6", "M43 18h6v5", "M49 39v5h-6", "M21 44h-6v-5"))
                   + f'<circle cx="32" cy="31" r="7" fill="{TEAL}"/><circle cx="32" cy="31" r="2.8" fill="{SAND}"/>',
                   ["org.kde.spectacle", "spectacle", "applets-screenshooter"]),
    "archive": (f'<rect x="17" y="23" width="30" height="22" rx="3" fill="{SAND}"/>'
                f'<rect x="15" y="16" width="34" height="8.5" rx="2.5" fill="#f3d3a6"/>'
                + "".join(f'<rect x="30.5" y="{y}" width="3" height="2.6" rx=".8" fill="#0e4f5c"/>' for y in (18, 24, 30, 36))
                + f'<rect x="28.5" y="38" width="7" height="5" rx="1.5" fill="{TEAL}"/>',
                ["org.kde.ark", "ark", "utilities-file-archiver"]),
    "ocean-look": (f'<circle cx="27" cy="26" r="9.5" fill="{TEAL_L}" opacity=".95"/>'
                   f'<circle cx="37" cy="26" r="9.5" fill="{SAND}" opacity=".9"/>'
                   f'<circle cx="32" cy="35" r="9.5" fill="{FOAM}" opacity=".85"/>',
                   ["ocean-look"]),
    "ocean-shift": (f'<path d="M19.5 27A13 13 0 0 1 42 22" {S} stroke="{TEAL_L}" stroke-width="3.6"/>'
                    f'<path d="M43.5 15.5l-.5 8-7.6-2.4z" fill="{TEAL_L}"/>'
                    f'<path d="M44.5 33A13 13 0 0 1 22 38" {S} stroke="{SAND}" stroke-width="3.6"/>'
                    f'<path d="M20.5 44.5l.5-8 7.6 2.4z" fill="{SAND}"/>',
                    ["ocean-shift"]),
}

# ------------------------------------------------------------------ folders
FOLDER = f"""<defs>
<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TEAL_L}"/><stop offset="1" stop-color="#0d9488"/></linearGradient>
</defs>
<path d="M6 15a4 4 0 0 1 4-4h14l5 5h25a4 4 0 0 1 4 4v30a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z" fill="{TEAL_D}"/>
<rect x="10" y="17" width="44" height="18" rx="2" fill="{FOAM}" opacity=".92"/>
<path d="M6 24a4 4 0 0 1 4-4h44a4 4 0 0 1 4 4v26a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z" fill="url(#f)"/>
<path d="M6 45c9-4 17 4 26 0s17-4 26 0v5a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z" fill="{SAND}" opacity=".95"/>"""
E = f'fill="none" stroke="{FOAM}" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.6"'
EMBLEMS = {
    "folder": ("", ["folder", "folder-open", "inode-directory"]),
    "home": (f'<path d="M24.5 34.5l7.5-6.5 7.5 6.5v6.5h-5v-4.5h-5v4.5h-5z" fill="{FOAM}"/>', ["user-home", "folder-home"]),
    "desktop": (f'<rect x="23.5" y="27" width="17" height="11" rx="2" {E}/><path d="M28.5 41.5h7" {E}/>', ["user-desktop", "folder-desktop"]),
    "documents": (f'<path d="M27 26.5h7l4 4V41a1 1 0 0 1-1 1H27a1 1 0 0 1-1-1V27.5a1 1 0 0 1 1-1z" fill="{FOAM}"/>'
                  f'<path d="M29 33h6M29 37h6" stroke="{TEAL_D}" stroke-width="1.8" stroke-linecap="round"/>',
                  ["folder-documents"]),
    "download": (f'<path d="M32 26.5v10M27.5 32.5l4.5 4.5 4.5-4.5M26 41h12" {E}/>', ["folder-download", "folder-downloads"]),
    "music": (f'<circle cx="29.5" cy="38.5" r="3.2" fill="{FOAM}"/><path d="M32.5 38.5v-12c3 .6 5.5 2.6 5.5 6" {E}/>', ["folder-music", "folder-sound"]),
    "pictures": (f'<path d="M23.5 41l5.5-7 4 4.5 3-3 4.5 5.5z" fill="{FOAM}"/><circle cx="37" cy="29.5" r="2.4" fill="{FOAM}"/>',
                 ["folder-pictures", "folder-images"]),
    "videos": (f'<path d="M28.5 27.5a1 1 0 0 1 1.5-.9l9.5 5.6a1 1 0 0 1 0 1.7L30 39.5a1 1 0 0 1-1.5-.9z" fill="{FOAM}"/>',
               ["folder-videos", "folder-video"]),
    "templates": (f'<path d="M27 26.5h10v15H27z" {E} stroke-dasharray="2.6 2.4"/>', ["folder-templates"]),
    "public": (f'<circle cx="28" cy="30" r="2.6" fill="{FOAM}"/><circle cx="36" cy="30" r="2.6" fill="{FOAM}"/>'
               f'<path d="M23.5 40a4.5 4.5 0 0 1 9 0M31.5 40a4.5 4.5 0 0 1 9 0" {E}/>', ["folder-publicshare", "folder-public"]),
}

TRASH_BODY = f"""<defs><linearGradient id="t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TEAL_L}"/><stop offset="1" stop-color="#0d9488"/></linearGradient></defs>
<path d="M18 22h28l-2.6 27a3.5 3.5 0 0 1-3.5 3.2H24.1a3.5 3.5 0 0 1-3.5-3.2z" fill="url(#t)"/>
<path d="M19.6 41c7-3 12 3 18 0s7-1.5 8-1L44.4 49a3.5 3.5 0 0 1-3.5 3.2H24.1a3.5 3.5 0 0 1-3.5-3.2z" fill="{SAND}" opacity=".95"/>
<path d="M27 27v11M32 27v11M37 27v11" stroke="{FOAM}" stroke-opacity=".55" stroke-width="2" stroke-linecap="round"/>"""
TRASH = {
    "user-trash": TRASH_BODY + f'<rect x="15" y="16" width="34" height="5.5" rx="2.5" fill="{SAND}"/>'
                               f'<rect x="27.5" y="11.5" width="9" height="5" rx="2" fill="none" stroke="{SAND}" stroke-width="2"/>',
    "user-trash-full": TRASH_BODY + f'<path d="M22 21l3-9 7 3 5-6 5 8 2 4z" fill="{FOAM}" stroke="{TEAL_D}" stroke-width="1.4" stroke-linejoin="round"/>'
                                    f'<g transform="rotate(-10 18 20)"><rect x="14" y="14" width="34" height="5.5" rx="2.5" fill="{SAND}"/></g>',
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
