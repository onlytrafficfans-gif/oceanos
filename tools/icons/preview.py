#!/usr/bin/env python3
"""Render a preview sheet of the Ocean icons on dark and light backgrounds."""
import io, os, sys
import cairosvg
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(ROOT, "profile/airootfs/usr/share/icons/Ocean-Base/scalable")
SHOW = [("places", n, l) for n, l in [("folder", "Folder"), ("user-home", "Home"), ("user-desktop", "Desktop"),
        ("folder-documents", "Documents"), ("folder-download", "Downloads"), ("folder-music", "Music"),
        ("folder-pictures", "Pictures"), ("folder-videos", "Videos"), ("folder-templates", "Templates"),
        ("folder-publicshare", "Public"), ("user-trash", "Trash"), ("user-trash-full", "Trash (full)")]] + \
       [("apps", n, l) for n, l in [("system-file-manager", "Files"), ("utilities-terminal", "Terminal"),
        ("preferences-system", "Settings"), ("org.kde.discover", "Software"), ("accessories-text-editor", "Text editor"),
        ("accessories-calculator", "Calculator"), ("utilities-system-monitor", "System monitor"),
        ("org.kde.gwenview", "Images"), ("org.kde.okular", "Documents"), ("org.kde.spectacle", "Screenshot"),
        ("org.kde.ark", "Archives"), ("ocean-look", "Ocean Look"), ("ocean-shift", "Ocean Shift")]]
def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/TTF/DejaVuSans.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()
cols, cell, icon = 9, 150, 96
rows = -(-len(SHOW) // cols)
out = Image.new("RGB", (cols * cell + 40, 2 * (rows * cell + 70) + 20), "#ffffff")
d = ImageDraw.Draw(out)
for k, (bg, fg, title) in enumerate((("#0a0b0d", "#e6e8eb", "Ocean (dark)"), ("#eef4f3", "#1f3a40", "Ocean Light"))):
    top = 10 + k * (rows * cell + 70)
    d.rectangle([10, top, out.width - 10, top + rows * cell + 60], fill=bg)
    d.text((30, top + 14), title, fill=fg, font=font(22))
    for i, (ctx, n, label) in enumerate(SHOW):
        png = cairosvg.svg2png(url=os.path.join(BASE, ctx, n + ".svg"), output_width=icon, output_height=icon)
        im = Image.open(io.BytesIO(png)).convert("RGBA")
        x = 20 + (i % cols) * cell + (cell - icon) // 2
        y = top + 50 + (i // cols) * cell
        out.paste(im, (x, y), im)
        w = d.textlength(label, font=font(15))
        d.text((20 + (i % cols) * cell + (cell - w) / 2, y + icon + 6), label, fill=fg, font=font(15))
# small-size check row
out.save(sys.argv[1])
print(out.size)
