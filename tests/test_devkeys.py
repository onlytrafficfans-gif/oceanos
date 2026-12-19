"""Ocean Keys (keyring + rotation), Developer Mode (helper limits, PATH, git),
Ocean Terminal config, new launchers and Ocean Get entries."""
import datetime as dt, importlib.machinery, json, os, stat, subprocess, sys, tempfile, unittest
import unittest.mock as um
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "profile", "airootfs")
sys.path.insert(0, os.path.join(ROOT, "usr/lib/ocean-keys"))
from oceankeys import core as keys  # noqa: E402
DEV = importlib.machinery.SourceFileLoader("ocean_developer", os.path.join(ROOT, "usr/bin/ocean-developer")).load_module()
HELPER = os.path.join(ROOT, "usr/lib/ocean/ocean-dev-helper")
APPDIR = Path(ROOT, "usr/share/applications")


class Keys(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.env = um.patch.dict(os.environ, {"XDG_CONFIG_HOME": self.t.name,
                                              "FAKE_KEYRING": os.path.join(self.t.name, "ring.json"),
                                              "OCEAN_AI_LIB": os.path.join(ROOT, "usr/lib/ocean-ai")})
        self.env.start()
        self.st = um.patch.object(keys, "SECRET_TOOL", os.path.join(HERE, "fixtures/keys/secret-tool"))
        self.st.start()

    def tearDown(self):
        self.st.stop(); self.env.stop(); self.t.cleanup()

    def test_secret_only_in_keyring(self):
        it = keys.add_item("Claude", "apikey", "sk-ant-SECRET1", "anthropic")
        listing = Path(self.t.name, "ocean-keys", "items.json")
        self.assertNotIn("SECRET1", listing.read_text())
        self.assertEqual(stat.S_IMODE(listing.stat().st_mode), 0o600)
        self.assertEqual(keys.get_secret(it["id"]), "sk-ant-SECRET1")

    def test_rotation_keeps_old_until_confirmed(self):
        it = keys.add_item("OpenAI", "apikey", "old-key", "openai", rotate_days=30)
        with self.assertRaises(keys.KeysError):
            keys.rotate(it["id"], "old-key")                       # same key refused
        keys.rotate(it["id"], "new-key")
        self.assertEqual(keys.get_secret(it["id"]), "new-key")
        self.assertEqual(keys.get_secret(it["id"], "previous"), "old-key")
        self.assertTrue(keys.load_items()[0]["old_pending"])
        keys.confirm_old_deleted(it["id"])
        self.assertIsNone(keys.get_secret(it["id"], "previous"))
        self.assertFalse(keys.load_items()[0]["old_pending"])

    def test_due_dates(self):
        it = {"rotated": "2026-01-01", "rotate_days": 90, "kind": "apikey"}
        self.assertEqual(keys.days_left(it, dt.date(2026, 3, 22)), 10)
        self.assertEqual(keys.status_text(it, dt.date(2026, 4, 5)), "Overdue by 4 days")
        self.assertEqual(keys.status_text({**it, "rotate_days": 0}), "No reminder")
        self.assertEqual(len(keys.due_items([it], dt.date(2026, 3, 28))), 1)
        self.assertEqual(len(keys.due_items([it], dt.date(2026, 2, 1))), 0)

    def test_chat_link_updates_chat_key(self):
        it = keys.add_item("Claude", "apikey", "k1", "anthropic")
        items = keys.load_items(); items[0]["use_for_chat"] = True; keys.save_items(items)
        keys.rotate(it["id"], "k2")
        chat = json.loads(Path(self.t.name, "ocean-ai", "keys.json").read_text())
        self.assertEqual(chat["claude"]["key"], "k2")

    def test_delete_clears_keyring(self):
        it = keys.add_item("x", "password", "pw")
        keys.delete_item(it["id"])
        self.assertIsNone(keys.get_secret(it["id"]))
        self.assertEqual(keys.load_items(), [])

    def test_generated_passwords(self):
        p = keys.generate_password(24)
        self.assertEqual(len(p), 24)
        self.assertTrue(any(c.isupper() for c in p) and any(c.isdigit() for c in p))
        self.assertNotEqual(p, keys.generate_password(24))
        self.assertEqual(len(keys.generate_password(3)), 8)


class DevHelper(unittest.TestCase):
    def run_helper(self, *args, uid="1000"):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "log")
            env = dict(os.environ, OCEAN_DEV_TEST="1", OCEAN_DEV_LOG=log,
                       OCEAN_DEV_SYSCTL=os.path.join(d, "sysctl.conf"), PKEXEC_UID=uid)
            # tests run as root in the build container: drop to nobody so TEST mode applies
            pre = (lambda: os.setuid(65534)) if os.geteuid() == 0 else None
            if pre:
                os.chmod(d, 0o777)
            r = subprocess.run([sys.executable, HELPER, *args], env=env, capture_output=True,
                               text=True, preexec_fn=pre)
            cmds = open(log).read().splitlines() if os.path.exists(log) else []
            sysctl = open(env["OCEAN_DEV_SYSCTL"]).read() if os.path.exists(env["OCEAN_DEV_SYSCTL"]) else ""
            return r.returncode, cmds, sysctl, r.stderr

    def test_docker_and_ssh(self):
        self.assertEqual(self.run_helper("docker", "on")[1], ["systemctl enable --now docker.socket"])
        code, cmds, _, _ = self.run_helper("ssh", "on")
        self.assertIn("systemctl enable --now sshd.service", cmds)
        self.assertIn("firewall-cmd --permanent --zone=public --add-service=ssh", cmds)

    def test_group_user_comes_from_pkexec_not_args(self):
        code, cmds, _, _ = self.run_helper("docker-group", "on", uid="0")
        self.assertNotEqual(code, 0)
        code, cmds, _, _ = self.run_helper("docker-group", "on", "root")
        self.assertEqual(code, 0)
        self.assertNotIn("root", cmds[0].split()[2])

    def test_only_listed_packages(self):
        code, cmds, _, _ = self.run_helper("install", "rust", "go")
        self.assertEqual(cmds, ["pacman -S --needed --noconfirm rustup go"])
        self.assertNotEqual(self.run_helper("install", "--overwrite=*")[0], 0)
        self.assertNotEqual(self.run_helper("install", "linux")[0], 0)
        self.assertNotEqual(self.run_helper("rm", "-rf")[0], 0)

    def test_watches(self):
        code, cmds, sysctl, _ = self.run_helper("watches", "on")
        self.assertIn("max_user_watches = 524288", sysctl)
        self.assertEqual(cmds, ["sysctl --system"])

    def test_never_touches_protections(self):
        src = open(HELPER).read()
        for bad in ("apparmor", "firewalld.service", "--panic", "reboot", "setenforce"):
            self.assertNotIn(bad, src.split('"""', 2)[2])
        pol = open(os.path.join(ROOT, "usr/share/polkit-1/actions/org.oceanos.dev.policy")).read()
        self.assertIn("<allow_active>auth_admin</allow_active>", pol)
        self.assertIn("/usr/lib/ocean/ocean-dev-helper", pol)

    def test_tool_list_matches_window(self):
        helper = importlib.machinery.SourceFileLoader("h", HELPER).load_module()
        self.assertEqual({k for k, _ in DEV.TOOLS}, set(helper.TOOLCHAINS))


class DevWindowLogic(unittest.TestCase):
    def test_path_env(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "environment.d", "90-ocean-dev.conf")
            DEV.set_dev_path(True, p)
            self.assertIn("$HOME/.cargo/bin", p.read_text())
            DEV.set_dev_path(False, p)
            self.assertFalse(p.exists())

    def test_git_and_ports(self):
        self.assertEqual(DEV.git_identity_cmds(" Ada ", "ada@x.io")[1][-1], "ada@x.io")
        with self.assertRaises(ValueError):
            DEV.git_identity_cmds("Ada", "not-an-email")
        ss = "LISTEN 0 4096 127.0.0.1:11434 0.0.0.0:*\nLISTEN 0 128 [::]:22 [::]:*\nLISTEN 0 128 0.0.0.0:22 0.0.0.0:*"
        self.assertEqual([p for p, _ in DEV.parse_ports(ss)], [22, 22, 11434])
        self.assertEqual(DEV.helper_cmd("ssh", "on")[:2], ["pkexec", "/usr/lib/ocean/ocean-dev-helper"])


class TerminalAndApps(unittest.TestCase):
    def test_terminal_config(self):
        conf = Path(ROOT, "usr/share/ocean/terminal/ghostty.conf").read_text()
        self.assertIn("background-blur = true", conf)
        self.assertIn("toggle_quick_terminal", conf)
        self.assertIn("config-file = /usr/share/ocean/terminal/ghostty.conf",
                      Path(ROOT, "etc/skel/.config/ghostty/config").read_text())
        self.assertIn("ocean.zsh", Path(ROOT, "etc/skel/.zshrc").read_text())
        kg = Path(ROOT, "etc/xdg/kdeglobals").read_text()
        self.assertIn("TerminalService=com.mitchellh.ghostty.desktop", kg)
        brand = Path(ROOT, "usr/lib/ocean/ocean-brand-apps").read_text()
        self.assertIn("com.mitchellh.ghostty.desktop|Ocean Terminal|ocean-terminal", brand)
        hook = Path(ROOT, "etc/pacman.d/hooks/ocean-branding.hook").read_text()
        self.assertIn("Target = ghostty", hook)

    def test_zsh_setup_runs(self):
        if not subprocess.run(["which", "zsh"], capture_output=True).returncode == 0:
            self.skipTest("zsh not installed here")
        with tempfile.TemporaryDirectory() as h:
            r = subprocess.run(["zsh", "-i", "-c", f"source {ROOT}/usr/share/ocean/terminal/ocean.zsh; ocean-help"],
                               env={"HOME": h, "PATH": os.environ["PATH"], "TERM": "dumb"},
                               capture_output=True, text=True)
            self.assertIn("split right", r.stdout)

    def test_new_launchers(self):
        names = {f.stem for f in APPDIR.glob("*.desktop")}
        for n in ("ocean-ai-kimi", "ocean-web-suno", "ocean-web-flow", "ocean-web-kling", "ocean-web-figma",
                  "ocean-app-builder", "ocean-get-zoom", "ocean-get-rustdesk", "ocean-get-ltx",
                  "ocean-get-antigravity", "ocean-get-flstudio", "ocean-keys", "ocean-developer",
                  "ocean-web-replit", "ocean-web-youtube", "ocean-web-cashapp", "ocean-web-stripe",
                  "ocean-web-shopify", "ocean-web-vercel", "ocean-web-hostinger", "ocean-web-base44",
                  "ocean-web-expo", "ocean-web-firebase", "ocean-web-googleplay", "ocean-web-facebook",
                  "ocean-web-instagram", "ocean-web-whatsapp", "ocean-screen-recorder",
                  "ocean-get-anydesk", "ocean-get-vscode", "ocean-get-pinokio"):
            self.assertIn(n, names)
        ab = (APPDIR / "ocean-app-builder.desktop").read_text()
        self.assertIn("Name=Ocean App Builder", ab)
        self.assertIn("Bolt", ab)                       # says what it runs on
        cat = json.load(open(Path(ROOT, "usr/share/ocean/get/apps.json")))["apps"]
        self.assertEqual(cat["zoom"]["flatpak"], "us.zoom.Zoom")
        self.assertEqual(cat["ltx-desktop"]["kind"], "appimage")
        self.assertIn("no Linux version", cat["fl-studio"]["note"])
        self.assertEqual(cat["vscode"]["flatpak"], "com.visualstudio.code")
        pk = Path(ROOT, "..", "packages.x86_64").read_text().split()
        for p in ("discord", "telegram-desktop", "clamav", "clamtk", "rkhunter", "lynis"):
            self.assertIn(p, pk)
        self.assertTrue(Path(ROOT, "etc/systemd/system/multi-user.target.wants/clamav-freshclam.service").is_symlink())

    def test_icons_exist(self):
        base = Path(ROOT, "usr/share/icons/hicolor")
        for f in APPDIR.glob("*.desktop"):
            icon = [l for l in f.read_text().splitlines() if l.startswith("Icon=")][0][5:]
            if icon.startswith("ocean-app-") or icon in ("ocean-keys", "ocean-devmode", "ocean-terminal"):
                self.assertTrue(list(base.glob(f"*/apps/{icon}.*")), f"{f.name}: {icon}")


class StudioMenu(unittest.TestCase):
    def test_studio_and_developer_sections(self):
        import xml.dom.minidom as m
        doc = m.parse(os.path.join(ROOT, "etc/xdg/menus/applications-merged/ocean-studio.menu"))
        names = [n.firstChild.data for n in doc.getElementsByTagName("Name")]
        for n in ("Studio", "Video", "Music and audio", "Photo and design", "3D and animation"):
            self.assertIn(n, names)
        self.assertEqual(len(doc.getElementsByTagName("Deleted")), 2)   # Graphics + Multimedia
        dirs = Path(ROOT, "usr/share/desktop-directories")
        for d in doc.getElementsByTagName("Directory"):
            self.assertTrue((dirs / d.firstChild.data).exists(), d.firstChild.data)
        self.assertIn("Name=Developer", (dirs / "ocean-developer.directory").read_text())

    def test_lmms_out_waveform_auto(self):
        pk = Path(ROOT, "..", "packages.x86_64").read_text().split()
        self.assertNotIn("lmms", pk)
        for f in Path(ROOT).rglob("*"):
            if f.is_file() and f.suffix in ("", ".json", ".desktop", ".qml", ".py", ".sh"):
                try:
                    self.assertNotIn("lmms", f.read_text().lower(), str(f))
                except UnicodeDecodeError:
                    pass
        svc = Path(ROOT, "etc/systemd/system/ocean-preinstall-apps.service").read_text()
        self.assertIn("ConditionPathExists=!/var/lib/ocean/preinstalled", svc)
        self.assertIn("com.tracktion.Waveform", Path(ROOT, "usr/lib/ocean/ocean-preinstall-apps").read_text())
        post = Path(ROOT, "usr/local/bin/ocean-post-install").read_text()
        self.assertIn("ocean-preinstall-apps.service", post)               # installed system only
        self.assertFalse(Path(ROOT, "etc/systemd/system/multi-user.target.wants/ocean-preinstall-apps.service").exists())
        cat = json.load(open(Path(ROOT, "usr/share/ocean/get/apps.json")))["apps"]
        self.assertEqual(cat["studio-pro"]["kind"], "page")


if __name__ == "__main__":
    unittest.main()
