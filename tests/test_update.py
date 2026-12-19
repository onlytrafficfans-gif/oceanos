"""Ocean update status: reads the last full upgrade from pacman.log and new
updates from checkupdates, caches them, refuses root. Uses a fake checkupdates."""
import importlib.machinery, json, os, sys, tempfile, unittest, unittest.mock as um

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..", "profile", "airootfs")
TOOL = os.path.join(ROOT, "usr/lib/ocean/ocean-update-status")
FIX = os.path.join(HERE, "fixtures", "update")
mod = importlib.machinery.SourceFileLoader("ocean_update_status", TOOL).load_module()


class Status(unittest.TestCase):
    def run_as_user(self, mode, argv=("--now",)):
        with tempfile.TemporaryDirectory() as d:
            env = {"PATH": os.path.join(FIX, "bin") + os.pathsep + os.environ["PATH"],
                   "FAKE_UPDATES": mode, "XDG_CACHE_HOME": d}
            with um.patch.dict(os.environ, env), um.patch("os.geteuid", return_value=1000), \
                 um.patch.object(mod, "LOG", os.path.join(FIX, "pacman.log")):
                return mod.main(list(argv)), d

    def test_last_full_upgrade_not_single_installs(self):
        self.assertEqual(mod.last_upgrade(os.path.join(FIX, "pacman.log")), "2026-12-16T07:42:15-08:00")
        self.assertIsNone(mod.last_upgrade("/nonexistent"))

    def test_updates_listed(self):
        r, _ = self.run_as_user("two")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertEqual(r["updates"][0], {"name": "brave-bin", "old": "1.85.2-1", "new": "1.86.0-1"})
        self.assertEqual(r["last_update"], "2026-12-16T07:42:15-08:00")

    def test_up_to_date_and_failure(self):
        self.assertEqual(self.run_as_user("none")[0]["count"], 0)
        r, _ = self.run_as_user("fail")
        self.assertFalse(r["ok"])
        self.assertIn("Cannot fetch updates", r["error"])
        self.assertEqual(r["last_update"], "2026-12-16T07:42:15-08:00")   # still shown

    def test_refuses_root(self):
        with um.patch("os.geteuid", return_value=0):
            self.assertFalse(mod.main([])["ok"])

    def test_cache_used_within_30_minutes(self):
        with tempfile.TemporaryDirectory() as d:
            env = {"PATH": os.path.join(FIX, "bin") + os.pathsep + os.environ["PATH"], "XDG_CACHE_HOME": d}
            with um.patch.dict(os.environ, {**env, "FAKE_UPDATES": "two"}), um.patch("os.geteuid", return_value=1000):
                first = mod.main(["--now"])
            with um.patch.dict(os.environ, {**env, "FAKE_UPDATES": "fail"}), um.patch("os.geteuid", return_value=1000):
                self.assertEqual(mod.main([])["count"], first["count"])     # from cache
                self.assertFalse(mod.main(["--now"])["ok"])                # forced check

    def test_installed(self):
        prof = open(os.path.join(ROOT, "..", "profiledef.sh")).read()
        self.assertIn('["/usr/lib/ocean/ocean-update-status"]="0:0:755"', prof)
        pk = open(os.path.join(ROOT, "..", "packages.x86_64")).read().split()
        for p in ("pacman-contrib", "discover", "packagekit-qt6"):
            self.assertIn(p, pk)


if __name__ == "__main__":
    unittest.main()
