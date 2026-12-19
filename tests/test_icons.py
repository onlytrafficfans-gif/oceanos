#!/usr/bin/env python3
"""Checks for the Ocean icon themes. Run: python3 tests/test_icons.py"""
import configparser
import glob
import os
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "profile/airootfs")
ICONS = os.path.join(A, "usr/share/icons")


def theme(name):
    c = configparser.ConfigParser(interpolation=None)
    c.optionxform = str
    c.read(os.path.join(ICONS, name, "index.theme"))
    return c


class Icons(unittest.TestCase):
    def test_svgs_are_valid_and_square(self):
        files = glob.glob(os.path.join(ICONS, "Ocean-Base/scalable/*/*.svg"))
        self.assertGreater(len(files), 40)
        for f in files:
            root = ET.parse(f).getroot()
            self.assertEqual(root.get("viewBox"), "0 0 64 64", f)

    def test_svgs_render(self):
        try:
            import cairosvg
        except ImportError:
            self.skipTest("cairosvg not installed")
        for f in glob.glob(os.path.join(ICONS, "Ocean-Base/scalable/*/*.svg")):
            for size in (16, 48, 256):
                self.assertTrue(cairosvg.svg2png(url=f, output_width=size, output_height=size).startswith(b"\x89PNG"), f)

    def test_inheritance(self):
        self.assertEqual(theme("Ocean")["Icon Theme"]["Inherits"].split(",")[0], "Ocean-Base")
        self.assertEqual(theme("Ocean-Light")["Icon Theme"]["Inherits"].split(",")[0], "Ocean-Base")
        self.assertIn("Papirus-Dark", theme("Ocean")["Icon Theme"]["Inherits"])
        self.assertIn("Papirus-Light", theme("Ocean-Light")["Icon Theme"]["Inherits"])
        base = theme("Ocean-Base")
        for d in base["Icon Theme"]["Directories"].split(","):
            self.assertIn(d, base)
            self.assertTrue(os.path.isdir(os.path.join(ICONS, "Ocean-Base", d)), d)

    def test_papirus_is_installed(self):
        pk = open(os.path.join(ROOT, "profile/packages.x86_64")).read().split()
        self.assertIn("papirus-icon-theme", pk)

    def test_defaults_use_ocean(self):
        for rel in ("etc/xdg/kdeglobals", "usr/share/plasma/look-and-feel/org.ocean.desktop/contents/defaults"):
            with open(os.path.join(A, rel)) as f:
                self.assertIn("Theme=Ocean\n", f.read(), rel)
        with open(os.path.join(A, "usr/bin/ocean-look")) as f:
            self.assertIn('"Ocean" if dark else "Ocean-Light"', f.read())

    def test_ocean_desktop_icons_exist(self):
        have = {os.path.splitext(os.path.basename(p))[0]
                for p in glob.glob(os.path.join(ICONS, "**/*.*"), recursive=True)}
        for f in glob.glob(os.path.join(A, "usr/share/applications/*.desktop")):
            with open(f) as fh:
                icon = next((l.split("=", 1)[1].strip() for l in fh if l.startswith("Icon=")), None)
            if icon:
                self.assertIn(icon, have, f)


if __name__ == "__main__":
    unittest.main(verbosity=1)
