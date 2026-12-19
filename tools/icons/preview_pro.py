#!/usr/bin/env python3
"""Preview sheet: Colloid icons with Ocean folder colours (argv: colloid dir, out.png)."""
import io, os, sys, cairosvg
from PIL import Image, ImageDraw, ImageFont
SRC = sys.argv[1]
def find(ctx, n, depth=0):
    for base in ("src", "links"):
        p = f"{SRC}/{base}/{ctx}/scalable/{n}.svg"
        if os.path.islink(p) and depth < 8:
            t = os.path.basename(os.readlink(p))[:-4]
            return find(ctx, t, depth + 1)
        if os.path.isfile(p):
            return p
PLACES = [("folder", "Folder"), ("user-home", "Home"), ("user-desktop", "Desktop"), ("folder-documents", "Documents"),
          ("folder-download", "Downloads"), ("folder-music", "Music"), ("folder-pictures", "Pictures"), ("folder-videos", "Videos"), ("user-trash", "Trash")]
APPS = [("system-file-manager", "Files"), ("org.kde.konsole", "Terminal"), ("preferences-system", "Settings"), ("plasmadiscover", "Software"),
        ("org.kde.kate", "Text editor"), ("firefox", "Firefox"), ("chromium", "Chromium"), ("steam", "Steam"), ("blender", "Blender"),
        ("krita", "Krita"), ("gimp", "GIMP"), ("inkscape", "Inkscape"), ("com.obsproject.Studio", "OBS"), ("org.kde.kdenlive", "Kdenlive"),
        ("audacity", "Audacity"), ("darktable", "darktable"), ("org.kde.okular", "Documents"), ("image-viewer", "Images")]
WAYS = [("A. Silver folders", "#aab2bc"), ("B. Gold folders", "#d1a64c"), ("C. Graphite folders", "#4b5058")]
def font(s):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
def render(path, size, recolor=None):
    data = open(path).read()
    if recolor:
        data = data.replace("#60c0f0", recolor)
    png = cairosvg.svg2png(bytestring=data.encode(), output_width=size, output_height=size)
    return Image.open(io.BytesIO(png)).convert("RGBA")
cell, icon, cols = 132, 80, 9
H = 60 + len(WAYS) * (cell + 40) + 2 * (cell + 10) + 60
img = Image.new("RGB", (cols * cell + 40, H), "#0a0b0d")
d = ImageDraw.Draw(img)
y = 20
for title, col in WAYS:
    d.text((24, y), title, fill="#e8c98a", font=font(20)); y += 34
    for i, (n, label) in enumerate(PLACES):
        p = find("places", n)
        if not p: continue
        im = render(p, icon, col); x = 20 + i * cell + (cell - icon) // 2
        img.paste(im, (x, y), im)
        w = d.textlength(label, font=font(14)); d.text((20 + i * cell + (cell - w) / 2, y + icon + 6), label, fill="#d8dbe0", font=font(14))
    y += cell + 6
d.text((24, y), "Apps (same in every option)", fill="#e8c98a", font=font(20)); y += 34
for i, (n, label) in enumerate(APPS):
    p = find("apps", n)
    if not p: print("missing", n); continue
    im = render(p, icon); x = 20 + (i % cols) * cell + (cell - icon) // 2; yy = y + (i // cols) * cell
    img.paste(im, (x, yy), im)
    w = d.textlength(label, font=font(14)); d.text((20 + (i % cols) * cell + (cell - w) / 2, yy + icon + 6), label, fill="#d8dbe0", font=font(14))
img.save(sys.argv[2]); print(img.size)
