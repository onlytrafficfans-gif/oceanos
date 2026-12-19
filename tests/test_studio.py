"""Ocean Studio: settings logic, menu, audio config, health checks, wiring."""
import json, os, resource, subprocess, sys, tempfile, unittest
from pathlib import Path
import xml.dom.minidom

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE = os.path.join(HERE, "..", "profile")
ROOT = os.path.join(PROFILE, "airootfs")
sys.path.insert(0, os.path.join(ROOT, "usr/lib/ocean-studio"))
from oceanstudio import core  # noqa: E402


def desktop(d, name, cats, extra=""):
    Path(d, name).write_text(f"[Desktop Entry]\nType=Application\nName={name[:-8].title()}\n"
                             f"Exec={name[:-8]}\nCategories={cats}\n{extra}"
                             "[Desktop Action new]\nName=New\nExec=x --new\n")


class Apps(unittest.TestCase):
    def setUp(self):
        self.sys = tempfile.mkdtemp()
        self.user = tempfile.mkdtemp()
        desktop(self.sys, "kdenlive.desktop", "AudioVideo;Video;", "MimeType=video/mp4;application/x-kdenlive;\n")
        desktop(self.sys, "ardour.desktop", "AudioVideo;Audio;", "MimeType=audio/x-wav;\n")
        desktop(self.sys, "krita.desktop", "Graphics;", "MimeType=image/png;\n")
        desktop(self.sys, "blender.desktop", "Graphics;3DGraphics;")
        desktop(self.sys, "qpwgraph.desktop", "AudioVideo;")
        desktop(self.sys, "kate.desktop", "Utility;TextEditor;")
        desktop(self.sys, "hidden.desktop", "AudioVideo;Video;", "NoDisplay=true\n")

    def scan(self):
        return {a["id"]: a for a in core.scan_apps([self.sys], self.user)}

    def test_layers(self):
        a = self.scan()
        self.assertEqual({k: v["layer"] for k, v in a.items()},
                         {"kdenlive.desktop": "video", "ardour.desktop": "audio", "krita.desktop": "photo",
                          "blender.desktop": "3d", "qpwgraph.desktop": "more"})

    def test_hide_and_show_roundtrip(self):
        a = self.scan()["krita.desktop"]
        core.set_app_visible(a, False, self.user)
        u = Path(self.user, "krita.desktop").read_text()
        main = u.split("[Desktop Action")[0]
        self.assertIn("NoDisplay=true", main)
        self.assertIn(core.MARK + "=true", main)
        self.assertNotIn("NoDisplay", u.split("[Desktop Action")[1])   # actions untouched
        self.assertFalse(self.scan()["krita.desktop"]["visible"])
        core.set_app_visible(self.scan()["krita.desktop"], True, self.user)
        self.assertFalse(Path(self.user, "krita.desktop").exists())
        self.assertTrue(self.scan()["krita.desktop"]["visible"])

    def test_never_touches_users_own_copy(self):
        Path(self.user, "ardour.desktop").write_text("[Desktop Entry]\nType=Application\nName=My Ardour\nNoDisplay=true\n")
        with self.assertRaises(PermissionError):
            core.set_app_visible(self.scan()["ardour.desktop"], True, self.user)
        self.assertIn("My Ardour", Path(self.user, "ardour.desktop").read_text())

    def test_can_undo_welcome_hiding(self):
        Path(self.user, "ardour.desktop").write_text("[Desktop Entry]\nType=Application\nNoDisplay=true\nX-Ocean-Welcome-Override=true\n")
        core.set_app_visible(self.scan()["ardour.desktop"], True, self.user)
        self.assertFalse(Path(self.user, "ardour.desktop").exists())

    def test_open_with_choices(self):
        apps = core.scan_apps([self.sys], self.user)
        self.assertEqual([a["id"] for a in core.apps_for_mime("video", apps)], ["kdenlive.desktop"])
        cmd = core.default_commands("audio", "ardour.desktop")[0]
        self.assertEqual(cmd[:3], ["xdg-mime", "default", "ardour.desktop"])
        self.assertIn("audio/flac", cmd)


class Settings(unittest.TestCase):
    def test_defaults_and_cleanup(self):
        d = tempfile.mkdtemp()
        p = Path(d, "s.json")
        self.assertEqual(core.load_settings(p)["order"], core.LAYER_IDS)
        p.write_text(json.dumps({"order": ["audio", "bogus"], "hidden_layers": ["3d", "x"],
                                 "audio_preset": "silly", "rate": 12345}))
        s = core.load_settings(p)
        self.assertEqual(s["order"][0], "audio")
        self.assertEqual(sorted(s["order"]), sorted(core.LAYER_IDS))
        self.assertEqual(s["hidden_layers"], ["3d"])
        self.assertEqual((s["audio_preset"], s["rate"]), ("safe", 48000))
        core.save_settings(s, p)
        self.assertEqual(core.load_settings(p), s)

    def test_menu_matches_system_menu(self):
        x = core.menu_xml(["audio", "video", "photo", "3d", "more"], ["3d"])
        dom = xml.dom.minidom.parseString(x)
        names = [n.firstChild.data for n in dom.getElementsByTagName("Menuname")]
        self.assertEqual(names, ["Music and audio", "Video", "Photo and design", "More studio tools"])
        system = Path(ROOT, "etc/xdg/menus/applications-merged/ocean-studio.menu").read_text()
        for _, menu_name, _ in core.LAYERS:
            self.assertIn(f"<Name>{menu_name}</Name>", system)
        self.assertIn("<Deleted/>", x)


class Audio(unittest.TestCase):
    def test_presets_and_conf(self):
        self.assertEqual(core.latency_ms(256, 48000), 5.3)
        for preset in core.AUDIO_PRESETS:
            for rate in core.RATES:
                c = core.audio_conf(preset, rate)
                self.assertIn(f"default.clock.rate          = {rate}", c)
                self.assertIn(f"default.clock.quantum       = {core.AUDIO_PRESETS[preset][0]}", c)
        with self.assertRaises(ValueError):
            core.audio_conf("safe", 12345)

    def test_write_and_reset(self):
        p = Path(tempfile.mkdtemp(), "conf.d/90.conf")
        core.write_audio("low", 96000, p)
        self.assertIn("256", p.read_text())
        cmds = core.reset_audio(p)
        self.assertFalse(p.exists())
        self.assertTrue(all(c[0] == "pw-metadata" for c in cmds))
        live = core.live_audio_commands("ultra", 44100)
        self.assertEqual(live[1][-1], "128")

    def test_system_conf_does_not_force_latency(self):
        c = Path(ROOT, "etc/pipewire/pipewire.conf.d/10-ocean-studio.conf").read_text()
        self.assertIn("allowed-rates", c)
        self.assertNotIn("default.clock.quantum ", c)


class Health(unittest.TestCase):
    INF = resource.RLIM_INFINITY

    def test_all_good(self):
        h = core.health(groups=["realtime", "audio"], rtprio=95, memlock=self.INF, pipewire=True,
                        profile="performance", governor="performance")
        self.assertTrue(all(ok for _, ok, _, _ in h))
        self.assertTrue(all(fix is None for *_, fix in h))

    def test_fixes_offered(self):
        h = {k: (ok, fix) for k, ok, _, fix in core.health(groups=[], rtprio=0, memlock=8 << 20,
                                                             pipewire=False, profile="balanced", governor="unknown")}
        self.assertEqual(h["realtime"], (False, "realtime-group"))
        self.assertEqual(h["rtprio"], (False, None))      # joining the group fixes it
        self.assertEqual(h["pipewire"], (False, "restart-audio"))
        self.assertEqual(h["power"], (False, "performance"))
        self.assertNotIn("governor", h)
        for fix in ("realtime-group", "performance", "restart-audio"):
            self.assertIn(fix, core.FIX_COMMANDS)
        self.assertEqual(core.FIX_COMMANDS["realtime-group"][0][:2], ["pkexec", "/usr/lib/ocean/ocean-dev-helper"])

    def test_helper_realtime_group(self):
        log = tempfile.mktemp()
        env = dict(os.environ, OCEAN_DEV_TEST="1", OCEAN_DEV_LOG=log, PKEXEC_UID=str(os.getuid()))
        if os.getuid() == 0:
            self.skipTest("test mode refuses root")
        r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "usr/lib/ocean/ocean-dev-helper"),
                            "realtime-group", "on"], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(" realtime", Path(log).read_text())


class Wiring(unittest.TestCase):
    def test_launchers_icons_permissions(self):
        apps = Path(ROOT, "usr/share/applications")
        icons = Path(ROOT, "usr/share/icons/hicolor/128x128/apps")
        self.assertIn("Exec=ocean-studio-settings", (apps / "ocean-studio-settings.desktop").read_text())
        self.assertTrue((icons / "ocean-studio.png").exists())
        for k in ("openshot", "reaper", "bitwig", "natron", "upscayl", "cardinal"):
            self.assertTrue((apps / f"ocean-get-{k}.desktop").exists(), k)
            self.assertTrue((icons / f"ocean-app-{k}.png").exists(), k)
        self.assertIn('["/usr/bin/ocean-studio-settings"]="0:0:755"', Path(PROFILE, "profiledef.sh").read_text())

    def test_studio_packages(self):
        pk = Path(PROFILE, "packages.x86_64").read_text().split()
        self.assertNotIn("openshot", pk)       # not in Arch repos: comes from Flathub
        for p in ("realtime-privileges", "lsp-plugins", "glaxnimate", "hugin", "soundfont-fluid"):
            self.assertIn(p, pk)

    def test_settings_window_refuses_root(self):
        src = Path(ROOT, "usr/bin/ocean-studio-settings").read_text()
        self.assertIn("os.geteuid() == 0", src)


if __name__ == "__main__":
    unittest.main()
