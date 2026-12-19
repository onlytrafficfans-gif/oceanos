"""Pro Wave: GitHub AppImage downloader, catalog entry, auto-install wiring."""
import hashlib, http.server, importlib.machinery, json, os, subprocess, sys, tempfile, threading, unittest
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE = os.path.join(HERE, "..", "profile")
ROOT = os.path.join(PROFILE, "airootfs")
GH = os.path.join(ROOT, "usr/lib/ocean/ocean-gh-appimage")
gh = importlib.machinery.SourceFileLoader("gh", GH).load_module()
PAT = r"(?i)(x86_64|amd64).*\.AppImage$"
PAYLOAD = b"\x7fELF fake appimage " * 100


class Server:
    """Tiny local stand-in for the GitHub API and download host."""
    def __init__(self, releases_fn):
        files = {}
        outer = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                if self.path.startswith("/repos/"):
                    body = json.dumps(releases_fn(outer.base)).encode()
                else:
                    body = files.get(self.path)
                    if body is None:
                        self.send_response(404); self.end_headers(); return
                self.send_response(200); self.end_headers(); self.wfile.write(body)
        self.files = files
        self.httpd = http.server.HTTPServer(("127.0.0.1", 0), H)
        self.base = f"http://127.0.0.1:{self.httpd.server_port}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self): self.httpd.shutdown()


def rel(base, tag, names, draft=False, pre=True):
    return {"tag_name": tag, "draft": draft, "prerelease": pre,
            "assets": [{"name": n, "browser_download_url": f"{base}/dl/{tag}/{n}"} for n in names]}


class Picker(unittest.TestCase):
    def test_skips_drafts_takes_prerelease(self):
        rs = [rel("x", "v9", ["Pro-Wave-x86_64.AppImage"], draft=True),
              rel("x", "v0.3.3", ["pro-wave_0.3.3_amd64.deb", "Pro-Wave_0.3.3_amd64.AppImage"]),
              rel("x", "v0.3.2", ["Pro-Wave-x86_64.AppImage"])]
        r, a = gh.pick(rs, PAT)
        self.assertEqual(r["tag_name"], "v0.3.3")
        self.assertEqual(a["name"], "Pro-Wave_0.3.3_amd64.AppImage")

    def test_no_match(self):
        self.assertEqual(gh.pick([rel("x", "v1", ["a.deb", "b-aarch64.AppImage"])], PAT), (None, None))

    def test_zsync_and_sha_files_are_not_picked(self):
        rs = [rel("x", "v1", ["P-x86_64.AppImage.zsync", "P-x86_64.AppImage.sha256", "P-x86_64.AppImage"])]
        self.assertEqual(gh.pick(rs, PAT)[1]["name"], "P-x86_64.AppImage")


class Download(unittest.TestCase):
    def run_gh(self, srv, dest):
        env = dict(os.environ, OCEAN_GH_API=srv.base)
        return subprocess.run([sys.executable, "-I", GH, "fabox-os/Pro-Wave", PAT, dest],
                              env=env, capture_output=True, text=True, timeout=30)

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.dest = os.path.join(self.tmp, "opt/Pro-Wave.AppImage")

    def test_verified_download(self):
        name = "Pro-Wave-x86_64.AppImage"
        srv = Server(lambda b: [rel(b, "v1", [name, "SHA256SUMS"])])
        srv.files[f"/dl/v1/{name}"] = PAYLOAD
        srv.files["/dl/v1/SHA256SUMS"] = f"{hashlib.sha256(PAYLOAD).hexdigest()}  {name}\n".encode()
        try:
            p = self.run_gh(srv, self.dest)
        finally:
            srv.close()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("Checksum verified", p.stdout)
        self.assertEqual(Path(self.dest).read_bytes(), PAYLOAD)
        self.assertTrue(os.access(self.dest, os.X_OK))

    def test_bad_checksum_rejected_and_cleaned(self):
        name = "Pro-Wave-x86_64.AppImage"
        srv = Server(lambda b: [rel(b, "v1", [name, name + ".sha256"])])
        srv.files[f"/dl/v1/{name}"] = PAYLOAD
        srv.files[f"/dl/v1/{name}.sha256"] = ("0" * 64 + "\n").encode()
        try:
            p = self.run_gh(srv, self.dest)
        finally:
            srv.close()
        self.assertEqual(p.returncode, 1)
        self.assertFalse(os.path.exists(self.dest))
        self.assertFalse(os.path.exists(self.dest + ".part"))

    def test_unverified_says_so(self):
        name = "Pro-Wave-x86_64.AppImage"
        srv = Server(lambda b: [rel(b, "v1", [name])])
        srv.files[f"/dl/v1/{name}"] = PAYLOAD
        try:
            p = self.run_gh(srv, self.dest)
        finally:
            srv.close()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("no checksum", p.stdout)

    def test_offline_fails_cleanly(self):
        env = dict(os.environ, OCEAN_GH_API="http://127.0.0.1:9")
        p = subprocess.run([sys.executable, "-I", GH, "fabox-os/Pro-Wave", PAT, self.dest],
                           env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, 1)
        self.assertIn("Could not reach GitHub", p.stderr)

    def test_no_linux_file_is_code_3(self):
        srv = Server(lambda b: [rel(b, "v1", ["Pro-Wave.dmg", "Pro-Wave.msi"])])
        try:
            p = self.run_gh(srv, self.dest)
        finally:
            srv.close()
        self.assertEqual(p.returncode, 3)

    def test_rejects_bad_repo(self):
        p = subprocess.run([sys.executable, "-I", GH, "../etc", PAT, self.dest], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)


class Wiring(unittest.TestCase):
    def test_catalog_launcher_icon(self):
        apps = json.loads(Path(ROOT, "usr/share/ocean/get/apps.json").read_text())["apps"]
        pw = apps["prowave"]
        self.assertEqual(pw["kind"], "github-appimage")
        self.assertEqual(pw["repo"], "fabox-os/Pro-Wave")
        d = Path(ROOT, "usr/share/applications/ocean-get-prowave.desktop").read_text()
        self.assertIn("Exec=ocean-get prowave", d)
        self.assertTrue(Path(ROOT, "usr/share/icons/hicolor/128x128/apps/ocean-app-prowave.png").exists())

    def test_fuse2_permissions_preinstall(self):
        pk = Path(PROFILE, "packages.x86_64").read_text().split()
        self.assertIn("fuse2", pk)
        self.assertIn('["/usr/lib/ocean/ocean-gh-appimage"]="0:0:755"', Path(PROFILE, "profiledef.sh").read_text())
        pre = Path(ROOT, "usr/lib/ocean/ocean-preinstall-apps").read_text()
        self.assertIn("fabox-os/Pro-Wave", pre)
        self.assertIn("/opt/ocean-apps/prowave/Pro-Wave.AppImage", pre)
        self.assertIn('"$rc" -eq 3', pre)


if __name__ == "__main__":
    unittest.main()
