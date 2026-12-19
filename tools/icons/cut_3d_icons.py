#!/usr/bin/env python3
"""Cut the owner's 3D icon renders out cleanly: find the tile (silver rim),
mask it with a smooth rounded square (drops shadow, halo and leftover
background), centre it on a transparent square canvas.

Usage: cut_3d_icons.py SRC_DIR OUT_DIR    (writes OUT_DIR/<name>.png, 1024 px)
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIZE, FILL = 1024, 0.90          # tile fills 90% of the canvas, like other app icons
SS = 4                           # supersampling for smooth mask edges


def tile_box(rgba):
    a = rgba[..., 3].astype(int)
    lum = rgba[..., :3].astype(int).mean(axis=2)
    core = (a > 235) & (lum > 110)            # silver rim, gloss and gold; not the dark shadow
    ys, xs = np.nonzero(core)
    # ignore stray specks: use 0.2/99.8 percentiles
    x0, x1 = np.percentile(xs, [0.2, 99.8]).astype(int)
    y0, y1 = np.percentile(ys, [0.2, 99.8]).astype(int)
    return x0, y0, x1, y1, core


def corner_radius(core, x0, y0, x1, y1):
    """Fit the rim's corner: how far in the first rim pixel sits on rows near the top."""
    w = x1 - x0
    best, err_best = 0.2 * w, 1e18
    rows = [y0 + k for k in range(2, int(0.15 * w), 4)]
    meas = []
    for y in rows:
        xs = np.nonzero(core[y, x0:x0 + w // 2])[0]
        if len(xs):
            meas.append((y - y0, xs[0]))
    for r in np.linspace(0.08 * w, 0.32 * w, 60):
        err = 0
        for k, dx in meas:
            if k < r:
                exp = r - np.sqrt(max(r * r - (r - k) ** 2, 0))
                err += (exp - dx) ** 2
        if err < err_best:
            best, err_best = r, err
    return best


def cut(path):
    im = Image.open(path).convert("RGBA")
    rgba = np.array(im)
    x0, y0, x1, y1, core = tile_box(rgba)
    r = corner_radius(core, x0, y0, x1, y1)
    inset = 2                                   # stay just inside the rim's outer edge
    mask = Image.new("L", (im.width * SS, im.height * SS), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [(x0 + inset) * SS, (y0 + inset) * SS, (x1 - inset) * SS, (y1 - inset) * SS], radius=r * SS, fill=255)
    mask = mask.resize(im.size, Image.LANCZOS)
    out = im.copy()
    out.putalpha(mask)                          # the tile is opaque glass; replace soft/partial alpha
    out = out.crop((x0, y0, x1 + 1, y1 + 1))
    side = max(out.size)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(out, ((side - out.width) // 2, (side - out.height) // 2))
    inner = int(SIZE * FILL)
    canvas = canvas.resize((inner, inner), Image.LANCZOS)
    final = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    final.paste(canvas, ((SIZE - inner) // 2, (SIZE - inner) // 2))
    return final, (x0, y0, x1, y1, round(r))


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    for n in sorted(os.listdir(src)):
        if n.endswith(".png"):
            img, info = cut(os.path.join(src, n))
            img.save(os.path.join(dst, n), optimize=True)
            print(n, "tile", info)


if __name__ == "__main__":
    main()
