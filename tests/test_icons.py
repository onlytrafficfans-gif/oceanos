#!/usr/bin/env python3
"""Checks for the Ocean icon themes (built from Colloid). Run: python3 tests/test_icons.py"""
import configparser
import glob
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "profile/airootfs")
ICONS = os.path.join(A, "usr/share/icons")


def theme(name):
    c = configparser.ConfigParser(interpolation=None, strict=False)
    c.optionxform = str
    c.read(os.path.join(ICONS, name, "index.theme"))
    return c


def lookup(theme_name, ctx, name):
    for f in glob.glob(os.path.join(ICONS, theme_name, ctx, "*", name + ".svg")):
        if os.path.exists(f):
            return f


def fd_lookup(theme_name, icon, size):
    """freedesktop Icon Theme Spec lookup within one theme (no inheritance)."""
    c = theme(theme_name)
    dirs = c["Icon Theme"]["Directories"].split(",")
    def matches(d):
        s = c[d]; sz = int(s["Size"]); typ = s.get("Type", "Threshold")
        if typ == "Fixed": return sz == size
        if typ == "Scalable": return int(s.get("MinSize", sz)) <= size <= int(s.get("MaxSize", sz))
        th = int(s.get("Threshold", 2)); return sz - th <= size <= sz + th
    for d in dirs:
        if matches(d):
            for ext in ("png", "svg"):
                f = os.path.join(ICONS, theme_name, d, f"{icon}.{ext}")
                if os.path.exists(f):
                    return f


class Icons(unittest.TestCase):
    def test_3d_icons_win(self):
        for t in ("Ocean", "Ocean-Light"):
            for icon in ("folder", "user-home", "user-trash", "utilities-terminal", "org.kde.konsole",
                         "preferences-system", "ocean-shift", "ocean-look", "ocean-ai-setup", "accessories-calculator"):
                for size in (16, 22, 32, 40, 48, 64, 128, 256):
                    f = fd_lookup(t, icon, size)
                    self.assertIsNotNone(f, (t, icon, size))
                    self.assertIn("/ocean3d/", f, (t, icon, size))

    def test_3d_icons_transparent_corners(self):
        from PIL import Image
        for f in glob.glob(os.path.join(ICONS, "Ocean-Light/ocean3d/*/256/*.png")):
            im = Image.open(f).convert("RGBA")
            self.assertEqual(im.size, (256, 256), f)
            for xy in ((0, 0), (255, 0), (0, 255), (255, 255), (12, 12)):
                self.assertEqual(im.getpixel(xy)[3], 0, (f, xy))
            self.assertEqual(im.getpixel((128, 128))[3], 255, f)

    def test_no_dangling_links(self):
        bad = [os.path.join(d, n) for t in ("Ocean", "Ocean-Light") for d, _, fs in os.walk(os.path.join(ICONS, t))
               for n in fs if os.path.islink(os.path.join(d, n)) and not os.path.exists(os.path.join(d, n))]
        self.assertEqual(bad, [])

    def test_directories_exist(self):
        for t in ("Ocean", "Ocean-Light"):
            c = theme(t)
            for d in c["Icon Theme"]["Directories"].split(","):
                self.assertTrue(os.path.isdir(os.path.join(ICONS, t, d)), f"{t}/{d}")

    def test_core_icons_resolve(self):
        need = {"places": ["folder", "user-home", "user-desktop", "folder-documents", "folder-download",
                           "folder-music", "folder-pictures", "folder-videos", "user-trash"],
                "apps": ["system-file-manager", "utilities-terminal", "preferences-system", "firefox",
                         "chromium", "steam", "blender", "krita", "gimp", "org.kde.kdenlive"]}
        for t in ("Ocean", "Ocean-Light"):
            for ctx, names in need.items():
                for n in names:
                    self.assertIsNotNone(lookup(t, ctx, n), f"{t}: {n}")

    def test_folders_are_ocean_coloured(self):
        for t in ("Ocean", "Ocean-Light"):
            with open(os.path.join(ICONS, t, "places/scalable/folder.svg")) as f:
                s = f.read()
            self.assertNotIn("#60c0f0", s, t)

    def test_render_samples(self):
        try:
            import cairosvg
        except ImportError:
            self.skipTest("cairosvg not installed")
        for t in ("Ocean", "Ocean-Light"):
            for ctx, n in (("places", "folder"), ("apps", "firefox"), ("places", "user-trash")):
                png = cairosvg.svg2png(url=lookup(t, ctx, n), output_width=48, output_height=48)
                self.assertTrue(png.startswith(b"\x89PNG"))

    def test_licence_shipped(self):
        self.assertTrue(os.path.isfile(os.path.join(A, "usr/share/licenses/ocean-icons/LICENSE")))

    def test_defaults_use_ocean(self):
        for rel in ("etc/xdg/kdeglobals", "usr/share/plasma/look-and-feel/org.ocean.desktop/contents/defaults"):
            with open(os.path.join(A, rel)) as f:
                self.assertIn("Theme=Ocean\n", f.read(), rel)
        with open(os.path.join(A, "usr/bin/ocean-look")) as f:
            self.assertIn('"Ocean" if dark else "Ocean-Light"', f.read())

    def test_ocean_desktop_icons_exist(self):
        have = {os.path.splitext(os.path.basename(p))[0]
                for p in glob.glob(os.path.join(ICONS, "hicolor/**/*.*"), recursive=True)}
        # Standard names (user-home, web-browser) may come from the Ocean theme itself.
        have |= {os.path.splitext(os.path.basename(p))[0]
                 for p in glob.glob(os.path.join(ICONS, "Ocean-Light/ocean3d/**/*.*"), recursive=True)}
        for f in glob.glob(os.path.join(A, "usr/share/applications/ocean-*.desktop")):
            with open(f) as fh:
                icon = next((l.split("=", 1)[1].strip() for l in fh if l.startswith("Icon=")), None)
            self.assertIn(icon, have, f)


if __name__ == "__main__":
    unittest.main(verbosity=1)
