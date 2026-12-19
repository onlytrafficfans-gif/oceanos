#!/usr/bin/env python3
"""Draws the small layout pictures that Ocean Look shows on its layout cards.
Schematic only: bars, icon squares and one window over the Ocean wallpaper.
Run from the repo root: python3 tools/look/make_previews.py"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2] / "profile/airootfs/usr/share"
OUT = ROOT / "ocean/look/previews"
W, H = 480, 270
BAR = (13, 27, 36, 235)
COLS = [(20, 184, 166), (232, 192, 140), (14, 165, 233), (16, 185, 129), (249, 115, 22), (13, 148, 136)]
APPS = Image.open(ROOT / "icons/hicolor/64x64/apps/ocean-apps.png").convert("RGBA")


def base():
    im = Image.open(ROOT / "wallpapers/Ocean/contents/images/1920x1080.png").convert("RGBA").resize((W, H))
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((95, 50, 335, 190), 8, fill=(13, 27, 36, 240))
    for i, c in enumerate([(16, 185, 129), (250, 204, 21), (239, 68, 68)]):
        d.ellipse((292 + i * 11, 55, 300 + i * 11, 63), fill=c)
    for y in range(75, 180, 13):
        d.rounded_rectangle((105, y, 325, y + 5), 2, fill=(51, 72, 84))
    return im, d


def icons(d, x, y, n, s=20, gap=6, vertical=False):
    for i in range(n):
        dx, dy = (0, i * (s + gap)) if vertical else (i * (s + gap), 0)
        d.rounded_rectangle((x + dx, y + dy, x + dx + s, y + dy + s), 5, fill=COLS[i % len(COLS)])


def tray(d, x, y):
    for i in range(3):
        d.ellipse((x + i * 10, y, x + i * 10 + 6, y + 6), fill=(255, 255, 255, 220))
    d.rounded_rectangle((x + 34, y - 1, x + 58, y + 7), 2, fill=(255, 255, 255, 220))


def apps(im, x, y, s=24):
    im.alpha_composite(APPS.resize((s, s)), (x, y))


def dock():
    im, d = base()
    icons(d, 12, 105, 3, 22, 8, vertical=True)
    apps(im, 8, H - 34, 28)
    tray(d, W - 70, 8)
    return im

def modern():
    im, d = base()
    d.rectangle((0, H - 30, W, H), fill=BAR)
    apps(im, 160, H - 27); icons(d, 190, H - 25, 5)
    tray(d, W - 70, H - 18)
    return im

def classic():
    im, d = base()
    d.rectangle((0, H - 26, W, H), fill=BAR)
    apps(im, 4, H - 25, 22)
    for i in range(3):
        d.rounded_rectangle((34 + i * 74, H - 21, 102 + i * 74, H - 5), 3, fill=COLS[i])
    tray(d, W - 70, H - 16)
    return im

def studio():
    im, d = base()
    d.rectangle((0, 0, W, 16), fill=BAR)
    for i in range(4):
        d.rounded_rectangle((8 + i * 26, 6, 28 + i * 26, 10), 2, fill=(255, 255, 255, 220))
    tray(d, W - 70, 5)
    d.rounded_rectangle((150, H - 36, 330, H - 6), 9, fill=BAR)
    icons(d, 160, H - 31, 6)
    return im

def focus():
    im, d = base()
    d.rectangle((0, 0, W, 16), fill=BAR)
    apps(im, 4, 1, 14)
    d.rounded_rectangle((W // 2 - 14, 5, W // 2 + 14, 11), 2, fill=(255, 255, 255, 220))
    tray(d, W - 70, 5)
    return im

def shelf():
    im, d = base()
    d.rectangle((0, H - 30, W, H), fill=BAR)
    apps(im, 6, H - 27)
    icons(d, 175, H - 25, 5)
    tray(d, W - 70, H - 18)
    return im

def sidebar():
    im, d = base()
    d.rectangle((0, 0, W, 16), fill=BAR)
    d.rounded_rectangle((W // 2 - 14, 5, W // 2 + 14, 11), 2, fill=(255, 255, 255, 220))
    tray(d, W - 70, 5)
    d.rectangle((0, 16, 34, H), fill=BAR)
    icons(d, 6, 26, 5, 22, 8, vertical=True)
    apps(im, 5, H - 30)
    return im

def compact():
    im, d = base()
    d.rectangle((0, H - 18, W, H), fill=BAR)
    apps(im, 3, H - 17, 16)
    icons(d, 24, H - 15, 5, 12, 5)
    tray(d, W - 70, H - 12)
    return im

def touch():
    im, d = base()
    d.rounded_rectangle((105, H - 52, 375, H - 6), 12, fill=BAR)
    apps(im, 113, H - 47, 36)
    icons(d, 157, H - 47, 4, 36, 8)
    tray(d, 314, H - 32)
    return im

def pantheon():
    im, d = base()
    d.rectangle((0, 0, W, 15), fill=BAR)
    apps(im, 4, 1, 13)
    d.rounded_rectangle((W // 2 - 14, 5, W // 2 + 14, 10), 2, fill=(255, 255, 255, 220))
    tray(d, W - 70, 4)
    d.rounded_rectangle((175, H - 34, 305, H - 6), 9, fill=BAR)
    icons(d, 184, H - 29, 4)
    return im


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for f in (dock, modern, classic, studio, focus, shelf, sidebar, compact, touch, pantheon):
        f().convert("RGB").save(OUT / f"{f.__name__}.png")
        print(OUT / f"{f.__name__}.png")
