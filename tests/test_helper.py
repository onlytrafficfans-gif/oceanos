"""Ocean Helper: Windows installer names map to the right Ocean OS answer,
and every app it offers to open is a real launcher id."""
import configparser, json, os, sys, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..", "profile", "airootfs")
sys.path.insert(0, os.path.join(ROOT, "usr/lib/ocean-helper"))
from oceanhelper.match import find, load, search_term  # noqa: E402

DB = os.path.join(ROOT, "usr/share/ocean/helper/windows-apps.json")
APPS = load(DB)


def read(*parts):
    with open(os.path.join(ROOT, *parts)) as f:
        return f.read()


class Matching(unittest.TestCase):
    def check(self, filename, name, kind):
        m = find(filename, APPS)
        self.assertEqual((m.name, m.kind), (name, kind), filename)

    def test_common_installers(self):
        self.check("ChromeSetup.exe", "Google Chrome", "installed")
        self.check("Firefox Installer.exe", "Firefox", "store")
        self.check("BraveBrowserSetup.exe", "Brave", "installed")
        self.check("SteamSetup.exe", "Steam", "installed")          # not "Teams"
        self.check("TeamsSetup_c_w_.exe", "Microsoft Teams", "web")
        self.check("OperaSetup.exe", "Opera", "store")
        self.check("vlc-3.0.21-win64.exe", "VLC", "store")
        self.check("npp.8.6.9.Installer.x64.exe", "Notepad++", "installed")
        self.check("VSCodeUserSetup-x64-1.96.exe", "Visual Studio Code", "store")
        self.check("Photoshop_Set-Up.exe", "Adobe Photoshop", "installed")
        self.check("Creative_Cloud_Set-Up.exe", "Adobe Creative Cloud", "none")
        self.check("EpicInstaller-15.17.1.msi", "Epic Games Launcher", "store")
        self.check("PolarSetup.exe", "Polar", "installed")

    def test_unknown_gives_search_term(self):
        m = find("SuperWidgetPro_Setup_v2.1.exe", APPS)
        self.assertEqual(m.kind, "unknown")
        self.assertEqual(search_term("OperaSetup.exe"), "opera")
        self.assertIn("super widget pro", m.target)

    def test_short_words_need_whole_word(self):
        self.assertEqual(find("barcode-tool.exe", APPS).kind, "unknown")   # not VS Code
        self.assertEqual(find("hedgehog.exe", APPS).kind, "unknown")       # not Edge


class Database(unittest.TestCase):
    def test_entries_valid(self):
        kinds = {"installed", "store", "web", "none"}
        apps_dir = os.path.join(ROOT, "usr/share/applications")
        for a in APPS:
            self.assertIn(a["kind"], kinds, a["name"])
            self.assertTrue(a["note"], a["name"])
            if a["kind"] == "web":
                self.assertTrue(a["target"].startswith("https://"), a["name"])
            if a["kind"] == "installed" and a["target"].startswith("ocean-"):
                self.assertTrue(os.path.isfile(os.path.join(apps_dir, a["target"])), a["target"])

    def test_no_wine_promise_for_adobe(self):
        for a in APPS:
            if "adobe" in a["name"].lower():
                self.assertIn("not run on Linux", a["note"], a["name"])

    def test_default_for_windows_programs(self):
        c = configparser.ConfigParser()
        c.read(os.path.join(ROOT, "etc/xdg/mimeapps.list"))
        self.assertEqual(c["Default Applications"]["application/x-ms-dos-executable"], "ocean-helper.desktop")
        self.assertIn("ocean-helper", read("usr/bin/ocean-helper"))

    def test_brave_is_default_browser(self):
        c = configparser.ConfigParser()
        c.read(os.path.join(ROOT, "etc/xdg/mimeapps.list"))
        d = c["Default Applications"]
        for t in ("text/html", "x-scheme-handler/http", "x-scheme-handler/https"):
            self.assertEqual(d[t], "brave-browser.desktop")
        pk = read("..", "packages.x86_64").split()
        self.assertIn("brave-bin", pk)
        self.assertNotIn("firefox", pk)
        self.assertIn("brave-bin", read("..", "..", "build.sh"))
        for f in os.listdir(os.path.join(ROOT, "usr/share/ocean/layouts")):
            self.assertNotIn("firefox.desktop", read("usr/share/ocean/layouts", f), f)

    def test_branding_script_and_hook(self):
        hook = read("etc/pacman.d/hooks/ocean-branding.hook")
        self.assertNotIn("remove from airootfs", hook)  # must stay on installed systems
        script = os.path.join(ROOT, "usr/lib/ocean/ocean-brand-apps")
        self.assertTrue(os.access(script, os.X_OK))
        s = read("usr/lib/ocean/ocean-brand-apps")
        for n in ("Ocean Files", "Ocean Settings", "Ocean Store", "Ocean Terminal", "Ocean Connect"):
            self.assertIn(n, s)


if __name__ == "__main__":
    unittest.main()
