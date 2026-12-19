"""Checks for the clean Ocean desktop: no desktop icons, a dock with one
tilted 3D Apps button, and see-through shadowless panel themes.
These are static checks of the profile files, not a test on a running Plasma."""
import json, os, re, unittest
import xml.etree.ElementTree as ET
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..", "profile", "airootfs")
P = lambda *a: os.path.join(ROOT, *a)
LAYOUT = P("usr/share/plasma/look-and-feel/org.ocean.desktop/contents/layouts/org.kde.plasma.desktop-layout.js")
DOCK = P("usr/share/ocean/layouts/dock.js")
ELS = ["center", "top", "bottom", "left", "right", "topleft", "topright", "bottomleft", "bottomright"]


def read(p):
    with open(p) as f:
        return f.read()


class Desktop(unittest.TestCase):
    def test_no_desktop_icons_for_new_users(self):
        self.assertFalse(os.path.exists(P("etc/skel/Desktop")))

    def test_dock_has_apps_home_internet_trash(self):
        for f in (LAYOUT, DOCK):
            s = read(f)
            self.assertIn('writeConfig("icon", "ocean-apps")', s, f)
            self.assertEqual(re.findall(r"applications:([\w.-]+)", s),
                             ["ocean-home.desktop", "ocean-internet.desktop"], f)
            self.assertIn('addWidget("org.kde.plasma.trash")', s, f)
            self.assertIn('alignment = "right"', s, f)  # tray + clock top right
            self.assertRegex(s, r'(panel|p)\.location = "left"')  # dock is a column on the left edge
            self.assertRegex(s, r'(panel|p)\.alignment = "center"')  # centered top to bottom
            self.assertRegex(s, r'(corner|c)\.location = "bottom"')  # Apps button alone,
            self.assertRegex(s, r'(corner|c)\.alignment = "left"')   # bottom-left corner
            self.assertRegex(s, r'(corner|c)\.addWidget\("org.kde.plasma.kickoff"\)')

    def test_home_and_internet_launchers_use_3d_icons(self):
        import configparser
        for name, icon in (("ocean-home", "user-home"), ("ocean-internet", "web-browser")):
            c = configparser.ConfigParser(interpolation=None)
            c.read(P(f"usr/share/applications/{name}.desktop"))
            e = c["Desktop Entry"]
            self.assertEqual(e["Icon"], icon)
            self.assertTrue(os.path.exists(P(f"usr/share/icons/Ocean-Light/ocean3d/places/48/{icon}.png")) or
                            os.path.exists(P(f"usr/share/icons/Ocean-Light/ocean3d/apps/48/{icon}.png")), icon)
            self.assertIn(e["Exec"].split()[0], ("dolphin", "firefox"))

    def test_apps_icon_all_sizes_transparent(self):
        for n in (16, 22, 24, 32, 48, 64, 128, 256, 512):
            p = P(f"usr/share/icons/hicolor/{n}x{n}/apps/ocean-apps.png")
            im = Image.open(p).convert("RGBA")
            self.assertEqual(im.size, (n, n))
            self.assertEqual(im.getpixel((0, 0))[3], 0, p)
            self.assertEqual(im.getpixel((n - 1, n - 1))[3], 0, p)

    def test_panel_themes_see_through_no_shadow(self):
        for name, fb in (("ocean-dark", "breeze-dark"), ("ocean-light", "breeze-light")):
            d = P("usr/share/plasma/desktoptheme", name)
            meta = json.loads(read(os.path.join(d, "metadata.json")))
            self.assertEqual(meta["KPlugin"]["Id"], name)
            self.assertIn(f"FallbackTheme={fb}", read(os.path.join(d, "plasmarc")))
            for sub in ("widgets", "translucent/widgets", "opaque/widgets"):
                root = ET.parse(os.path.join(d, sub, "panel-background.svg")).getroot()
                ids = {e.get("id"): e for e in root.iter() if e.get("id")}
                for pre in ("", "floating-"):
                    for e in ELS:
                        self.assertIn(pre + e, ids)
                for e in ELS[1:]:
                    self.assertIn("shadow-" + e, ids)
                for k, e in ids.items():
                    if e.get("fill-opacity") is not None:
                        self.assertEqual(float(e.get("fill-opacity")), 0.0, k)

    def test_defaults_use_ocean_panel_theme(self):
        self.assertRegex(read(P("usr/share/plasma/look-and-feel/org.ocean.desktop/contents/defaults")),
                         r"\[plasmarc\]\[Theme\]\nname=ocean-dark")
        s = read(P("usr/bin/ocean-look"))
        self.assertIn('"ocean-dark" if dark else "ocean-light"', s)


    def test_every_ocean_look_layout_has_script_and_preview(self):
        import ast
        tree = ast.parse(read(P("usr/bin/ocean-look")))
        layouts = next(n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
                       and getattr(n.targets[0], "id", "") == "LAYOUTS")
        keys = [e.elts[0].value for e in layouts.elts]
        self.assertGreaterEqual(len(keys), 10)
        for k in keys:
            self.assertTrue(os.path.isfile(P(f"usr/share/ocean/layouts/{k}.js")), k)
            self.assertTrue(os.path.isfile(P(f"usr/share/ocean/look/previews/{k}.png")), k)
            self.assertIn("panels().forEach", read(P(f"usr/share/ocean/layouts/{k}.js")), k)

    def test_zorin_pro_gap_apps_listed(self):
        pk = set(read(os.path.join(ROOT, "..", "packages.x86_64")).split())
        for name in ("libreoffice-fresh", "wine", "winetricks", "kdeconnect", "deskflow", "krdp",
                     "xournalpp", "keepassxc", "librecad", "vym", "foliate", "akregator",
                     "kmymoney", "merkuro", "plasma-camera", "blanket"):
            self.assertIn(name, pk)
        self.assertIn('<service name="kdeconnect"/>', read(P("etc/firewalld/zones/public.xml")))


if __name__ == "__main__":
    unittest.main()
