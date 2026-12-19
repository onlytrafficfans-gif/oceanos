"""Ocean Welcome and Ocean Get: answers -> pins, section order, Pro/18+
visibility for this user only; on-demand installs are per-user Flathub only."""
import configparser, importlib.machinery, json, os, sys, tempfile, unittest, unittest.mock as um
from pathlib import Path

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..", "profile", "airootfs")
sys.path.insert(0, os.path.join(ROOT, "usr/lib/ocean-welcome"))
from oceanwelcome import core  # noqa: E402
GET = importlib.machinery.SourceFileLoader(
    "ocean_get", os.path.join(ROOT, "usr/bin/ocean-get")).load_module()
APPDIR = Path(ROOT, "usr/share/applications")


def fake_apps(d, names, extra=None):
    for n in names:
        (d / f"{n}.desktop").write_text(f"[Desktop Entry]\nType=Application\nName={n}\nExec={n}\n")
    for n, body in (extra or {}).items():
        (d / f"{n}.desktop").write_text(body)


class Pins(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.d = Path(self.t.name)
        fake_apps(self.d, ["org.kde.dolphin", "brave-browser", "org.kde.krita", "gimp",
                           "org.kde.kdenlive", "ocean-web-capcut", "code-oss", "ardour9",
                           "ocean-get-github-desktop", "ocean-ai-claude", "ocean-ai-chatgpt"])

    def tearDown(self):
        self.t.cleanup()

    def test_answers_put_their_apps_first(self):
        p = core.pins_for({"roles": ["artist"], "make": ["music"], "ai": ["claude"]}, [self.d])
        self.assertEqual(p[:2], ["org.kde.dolphin", "brave-browser"])
        self.assertEqual(p[2:7], ["org.kde.krita", "gimp", "org.kde.kdenlive", "ocean-web-capcut", "ardour9"])
        self.assertIn("ocean-ai-claude", p)

    def test_missing_apps_skipped_and_no_repeats(self):
        p = core.pins_for({"roles": ["artist"], "make": ["video", "photo"]}, [self.d])
        self.assertEqual(len(p), len(set(p)))
        self.assertNotIn("org.inkscape.Inkscape", p)       # not installed in fake dir

    def test_core_edition_leaves_out_pro_apps(self):
        p = core.pins_for({"roles": ["artist", "dev"], "edition": "core"}, [self.d])
        self.assertNotIn("ocean-web-capcut", p)
        self.assertNotIn("ocean-get-github-desktop", p)
        self.assertIn("code-oss", p)

    def test_section_order(self):
        o = core.section_order({"roles": ["dev"], "make": ["music"], "ai": ["claude"]})
        self.assertEqual(o[:3], ["ai", "dev", "studio"])
        self.assertEqual(sorted(o), sorted(core.SECTIONS))

    def test_save_writes_json(self):
        f = self.d / "cfg" / "welcome.json"
        data = core.save({"roles": ["gamer"]}, f, [self.d])
        self.assertTrue(json.loads(f.read_text())["done"])
        self.assertEqual(core.load(f)["roles"], ["gamer"])
        self.assertIn("pins", data)
        self.assertEqual(core.load(self.d / "nope.json")["done"], False)

    def test_every_app_key_in_answers_is_known(self):
        for _k, _l, sec, apps in core.ROLES + core.MAKES:
            self.assertIn(sec, core.SECTIONS)
            for a in apps:
                self.assertIn(a, core.APPS)
        self.assertEqual(len(core.ROLES), 6)


class Visibility(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.sys = Path(self.t.name, "sys"); self.sys.mkdir()
        self.user = Path(self.t.name, "user")
        fake_apps(self.sys, ["plain"], {
            "pro-app": "[Desktop Entry]\nType=Application\nName=P\nExec=p\nCategories=X-Ocean-Pro;\n",
            "adult-app": "[Desktop Entry]\nType=Application\nName=A\nExec=a\n"
                         "Categories=X-Ocean-AI;X-Ocean-Adult;\nNoDisplay=true\n"})

    def tearDown(self):
        self.t.cleanup()

    def nodisplay(self, name):
        cp = configparser.ConfigParser(interpolation=None); cp.optionxform = str
        cp.read(self.user / f"{name}.desktop")
        return cp["Desktop Entry"]["NoDisplay"]

    def test_defaults_need_no_copies(self):
        r = core.apply_visibility({"edition": "pro", "adult": False}, [self.sys], self.user)
        self.assertEqual(r, {"pro-app": True, "adult-app": False})
        self.assertFalse(self.user.exists() and any(self.user.iterdir()))

    def test_core_hides_pro_and_adult_opt_in_shows(self):
        core.apply_visibility({"edition": "core", "adult": True}, [self.sys], self.user)
        self.assertEqual(self.nodisplay("pro-app"), "true")
        self.assertEqual(self.nodisplay("adult-app"), "false")
        self.assertFalse((self.user / "plain.desktop").exists())
        # switching back removes our copies
        core.apply_visibility({"edition": "pro", "adult": False}, [self.sys], self.user)
        self.assertEqual(list(self.user.iterdir()), [])

    def test_never_touches_someone_elses_copy(self):
        self.user.mkdir()
        mine = "[Desktop Entry]\nType=Application\nName=Mine\nExec=p\nCategories=X-Ocean-Pro;\n"
        (self.user / "pro-app.desktop").write_text(mine)
        core.apply_visibility({"edition": "core"}, [self.sys], self.user)
        self.assertEqual((self.user / "pro-app.desktop").read_text(), mine)

    def test_real_launchers_flagged(self):
        r = core.apply_visibility({"edition": "core", "adult": False}, [APPDIR], self.user)
        self.assertFalse(r["ocean-ai-perchance"])
        self.assertFalse(r["ocean-web-capcut"])
        self.assertNotIn("ocean-get-waveform", r)              # free app: never hidden
        r = core.apply_visibility({"edition": "pro", "adult": False}, [APPDIR], self.user)
        self.assertFalse(r["ocean-ai-perchance"])          # 18+ stays off unless chosen
        self.assertTrue(r["ocean-web-capcut"])


class Get(unittest.TestCase):
    def test_catalog_and_launchers_match(self):
        apps = GET.load(os.path.join(ROOT, "usr/share/ocean/get/apps.json"))
        used = set()
        for f in APPDIR.glob("ocean-get-*.desktop"):
            exe = [l for l in f.read_text().splitlines() if l.startswith("Exec=")][0]
            key = exe.split()[1]
            self.assertIn(key, apps, f.name)
            used.add(key)
        self.assertEqual(used, set(apps))
        for a in apps.values():
            self.assertIn(a["kind"], ("flatpak", "page", "appimage", "github-appimage"))
            self.assertTrue(a.get("flatpak") or a.get("repo") or a.get("url", "").startswith("https://"))
            if a["kind"] == "appimage":
                cmds = GET.appimage_commands(a)
                self.assertIn("=https", cmds[1])
                self.assertTrue(cmds[-1][-1].endswith(a["file"]))

    def test_installs_are_per_user_flathub(self):
        cmds = GET.install_commands({"flatpak": "com.tracktion.Waveform"})
        for c in cmds:
            self.assertEqual(c[0], "flatpak")
            self.assertIn("--user", c)
            self.assertNotIn("sudo", c)
        self.assertTrue(cmds[0][-1].startswith("https://dl.flathub.org/"))

    def test_refuses_root(self):
        with um.patch("os.geteuid", return_value=0):
            self.assertEqual(GET.main(["ocean-get", "waveform"]), 1)


class Profile(unittest.TestCase):
    def test_packages_and_permissions(self):
        pk = set(l.strip() for l in open(os.path.join(ROOT, "..", "packages.x86_64"))
                 if l.strip() and not l.startswith("#"))
        for p in ("openshot", "flowblade", "gparted", "impression", "bleachbit", "code",
                  "docker", "github-cli", "android-tools", "kdeconnect", "flatpak"):
            self.assertIn(p, pk)
        prof = open(os.path.join(ROOT, "..", "profiledef.sh")).read()
        for exe in ("/usr/bin/ocean-welcome", "/usr/bin/ocean-get"):
            self.assertIn(f'["{exe}"]="0:0:755"', prof)

    def test_welcome_runs_at_first_login_and_not_as_root(self):
        auto = Path(ROOT, "etc/xdg/autostart")
        self.assertIn("ocean-welcome --first-run", (auto / "ocean-welcome.desktop").read_text())
        self.assertFalse((auto / "ocean-look-welcome.desktop").exists())
        src = Path(ROOT, "usr/bin/ocean-welcome").read_text()
        self.assertIn("os.geteuid() == 0", src)
        self.assertIn("/run/archiso", src)
        for f in APPDIR.glob("*.desktop"):
            self.assertNotIn("sudo", f.read_text(), f.name)
            self.assertNotIn("pkexec", f.read_text().replace("ocean-shift", ""), f.name)


if __name__ == "__main__":
    unittest.main()
