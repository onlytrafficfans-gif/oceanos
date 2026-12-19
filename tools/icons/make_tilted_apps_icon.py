#!/usr/bin/env python3
"""Make the dock's Apps button: the Ocean logo tilted back in 3D, as if it
lies on the wallpaper. No drop shadow. Writes hicolor 'ocean-apps' PNGs."""
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HI = os.path.join(ROOT, "profile/airootfs/usr/share/icons/hicolor")
SRC = os.path.join(HI, "512x512/apps/ocean-logo.png")


def coeffs(dst, src):
    """PIL perspective coefficients mapping output (dst) points to input (src) points."""
    m = []
    for (x, y), (u, v) in zip(dst, src):
        m.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); m.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    b = np.array([c for p in src for c in p], dtype=float)
    return np.linalg.solve(np.array(m, dtype=float), b).tolist()


def tilt(img, back=0.30, squash=0.80):
    """Lean the top edge away from the viewer: narrower at the top, a little shorter."""
    w, h = img.size
    S = 1024
    big = img.resize((S, S), Image.LANCZOS)
    top_inset = S * back / 2
    top_y = S * (1 - squash)
    dst = [(top_inset, top_y), (S - top_inset, top_y), (S, S), (0, S)]
    src = [(0, 0), (S, 0), (S, S), (0, S)]
    out = big.transform((S, S), Image.PERSPECTIVE, coeffs(dst, src), Image.BICUBIC)
    # recentre vertically, keep it square
    bbox = out.getbbox()
    cropped = out.crop(bbox)
    side = max(cropped.size)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(cropped, ((side - cropped.width) // 2, (side - cropped.height) // 2))
    return canvas


def main():
    logo = Image.open(SRC).convert("RGBA")
    t = tilt(logo)
    for s in (16, 22, 24, 32, 48, 64, 128, 256, 512):
        d = os.path.join(HI, f"{s}x{s}/apps")
        os.makedirs(d, exist_ok=True)
        t.resize((s, s), Image.LANCZOS).save(os.path.join(d, "ocean-apps.png"), optimize=True)
    print("ocean-apps written")


if __name__ == "__main__":
    main()
