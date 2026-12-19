#!/usr/bin/env python3
"""Tests for Ocean Shift discovery and the privileged helper.

The helper is exercised for real (as a subprocess) in its test mode, which only
works for a non-root caller: when this suite runs as root it drops to the
'nobody' user with setpriv. efibootmgr and grub-reboot are replaced by fakes
that keep their state in a temp directory, so no firmware or boot setting of
the machine running the tests is read or changed.

Run: python3 tests/test_shift.py
"""
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "profile/airootfs/usr/lib/ocean-shift")
FIX = os.path.join(ROOT, "tests/fixtures")
sys.path.insert(0, LIB)
from oceanshift import discovery as d  # noqa: E402


def fixture(*p):
    with open(os.path.join(FIX, *p)) as f:
        return f.read()


class ParseEfi(unittest.TestCase):
    def test_single_os(self):
        st = d.parse_efibootmgr(fixture("efi/single-ocean.txt"))
        self.assertEqual(st["current"], "0000")
        self.assertIsNone(st["next"])
        self.assertEqual(st["order"], ["0000", "0001"])
        self.assertEqual(st["entries"][0]["loader"], r"\EFI\Ocean\grubx64.efi")
        ts = d.uefi_targets(fixture("efi/single-ocean.txt"))
        # "UEFI OS" (no loader, unknown) is not listed; Ocean is listed as current
        self.assertEqual([(t.ident, t.os_id, t.current) for t in ts], [("0000", "ocean", True)])

    def test_windows_dual_boot(self):
        ts = d.uefi_targets(fixture("efi/windows-dual.txt"))
        by = {t.ident: t for t in ts}
        self.assertEqual(set(by), {"0000", "0002"})       # PXE and USB stick filtered out
        self.assertEqual(by["0000"].os_id, "windows")
        self.assertTrue(by["0000"].available)
        self.assertFalse(by["0000"].current)
        self.assertTrue(by["0002"].current)

    def test_multiple_linux_old_efibootmgr_format(self):
        st = d.parse_efibootmgr(fixture("efi/multi-linux-legacy-format.txt"))
        self.assertEqual(st["next"], "0003")
        labels = {e["num"]: e["label"] for e in st["entries"]}
        self.assertEqual(labels["0002"], "ubuntu")
        self.assertEqual(labels["0005"], "Linux Mint")
        ts = {t.ident: t for t in d.uefi_targets(fixture("efi/multi-linux-legacy-format.txt"))}
        self.assertEqual(ts["0003"].os_id, "fedora")
        self.assertFalse(ts["0005"].available)              # inactive entry
        self.assertIn("turned off", ts["0005"].reason)

    def test_broken_and_garbage_entries(self):
        st = d.parse_efibootmgr(fixture("efi/broken-entries.txt"))
        self.assertEqual([e["num"] for e in st["entries"]], ["0000", "0007", "0008"])
        ts = {t.ident: t for t in d.uefi_targets(fixture("efi/broken-entries.txt"))}
        self.assertFalse(ts["0007"].available)              # no loader file
        self.assertFalse(ts["0008"].available)              # inactive

    def test_empty_input(self):
        self.assertEqual(d.parse_efibootmgr("")["entries"], [])
        self.assertEqual(d.uefi_targets(""), [])


class ParseGrub(unittest.TestCase):
    def test_submenu_ids(self):
        es = d.parse_grub_cfg(fixture("grub/arch-submenu.cfg"))
        ids = [e["id"] for e in es]
        self.assertIn("gnulinux-simple-1234", ids)
        self.assertIn("gnulinux-advanced-1234>gnulinux-linux-lts-advanced-1234", ids)
        self.assertIn("osprober-efi-ABCD-1234", ids)

    def test_recovery_finds_lts_in_submenu(self):
        t = d.recovery_target(fixture("grub/arch-submenu.cfg"))
        self.assertTrue(t.available)
        self.assertEqual(t.ident, "gnulinux-advanced-1234>gnulinux-linux-lts-advanced-1234")

    def test_recovery_flat_menu(self):
        t = d.recovery_target(fixture("grub/flat.cfg"))
        self.assertEqual(t.ident, "gnulinux-linux-lts-advanced-1234")

    def test_recovery_missing(self):
        t = d.recovery_target("menuentry 'Ocean OS' {\n}\n")
        self.assertFalse(t.available)
        self.assertIn("No fallback", t.reason)

    def test_grub_targets_skip_submenu_and_firmware(self):
        with tempfile.NamedTemporaryFile("w", suffix=".cfg", delete=False) as f:
            f.write(fixture("grub/arch-submenu.cfg"))
        try:
            names = [t.name for t in d.grub_targets(f.name)]
        finally:
            os.unlink(f.name)
        self.assertEqual(names, ["Ocean OS", "Windows Boot Manager (on /dev/nvme0n1p1)"])


FAKE_EFIBOOTMGR = """#!/bin/bash
# Fake efibootmgr. State: $DIR/next (BootNext), $DIR/refuse (firmware ignores -n)
DIR=%(dir)s
case "$1" in
  -v) if [[ -s $DIR/next ]]; then
          awk -v n="$(cat $DIR/next)" 'NR==1{print; print "BootNext: " n; next} !/^BootNext:/' $DIR/efi.txt
      else grep -v '^BootNext:' $DIR/efi.txt; fi ;;
  -n) [[ -e $DIR/refuse ]] || echo "$2" > $DIR/next; echo "-n $2" >> $DIR/calls ;;
  -N) : > $DIR/next; echo "-N" >> $DIR/calls ;;
  *) exit 9 ;;
esac
"""
FAKE_GRUB_REBOOT = """#!/bin/bash
echo "$1" >> %(dir)s/grub-calls
"""


class Helper(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ocean-shift-test-")
        os.chmod(self.tmp, 0o777)
        self.lib = os.path.join(self.tmp, "lib")
        shutil.copytree(LIB, self.lib, ignore=shutil.ignore_patterns("__pycache__"))
        for name, body in (("efibootmgr", FAKE_EFIBOOTMGR), ("grub-reboot", FAKE_GRUB_REBOOT)):
            p = os.path.join(self.tmp, name)
            with open(p, "w") as f:
                f.write(body % {"dir": self.tmp})
            os.chmod(p, 0o755)
        shutil.copy(os.path.join(FIX, "grub/arch-submenu.cfg"), os.path.join(self.tmp, "grub.cfg"))
        self.use_efi("windows-dual.txt")
        for root, dirs, files in os.walk(self.tmp):
            for x in dirs + files:
                os.chmod(os.path.join(root, x), 0o777)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def use_efi(self, name):
        p = os.path.join(self.tmp, "efi.txt")
        shutil.copy(os.path.join(FIX, "efi", name), p)
        os.chmod(p, 0o666)

    def run_helper(self, *args, test_mode=True):
        env = {"PATH": "/usr/bin:/bin", "OCEAN_SHIFT_EFIBOOTMGR": os.path.join(self.tmp, "efibootmgr"),
               "OCEAN_SHIFT_GRUB_REBOOT": os.path.join(self.tmp, "grub-reboot"),
               "OCEAN_SHIFT_GRUB_CFG": os.path.join(self.tmp, "grub.cfg"),
               "OCEAN_SHIFT_PACMAN_LOCK": os.path.join(self.tmp, "db.lck")}
        if test_mode:
            env["OCEAN_SHIFT_TEST"] = "1"
        cmd = [sys.executable, "-I", os.path.join(self.lib, "ocean-shift-helper"), *args]
        if os.geteuid() == 0:
            cmd = ["setpriv", "--reuid=65534", "--regid=65534", "--clear-groups", *cmd]
        return subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=self.tmp)

    def read(self, name):
        p = os.path.join(self.tmp, name)
        if not os.path.exists(p):
            return ""
        with open(p) as f:
            return f.read()

    def test_refuses_without_root_outside_test_mode(self):
        p = self.run_helper("bootnext", "0000", test_mode=False)
        self.assertEqual(p.returncode, 77)
        self.assertEqual(self.read("calls"), "")

    def test_root_ignores_test_overrides(self):
        if os.geteuid() != 0:
            self.skipTest("needs root to check")
        env = dict(os.environ, OCEAN_SHIFT_TEST="1",
                   OCEAN_SHIFT_EFIBOOTMGR=os.path.join(self.tmp, "efibootmgr"))
        code = ("import importlib.util,sys;sys.argv=['x'];"
                "s=importlib.util.spec_from_loader('h',None);"
                f"src=open({os.path.join(self.lib, 'ocean-shift-helper')!r}).read().replace('main(sys.argv[1:])','pass');"
                f"sys.path.insert(0,{self.lib!r});ns={{'__file__':{os.path.join(self.lib,'ocean-shift-helper')!r},'__name__':'h'}};"
                "exec(src,ns);print(ns['TEST'],ns['EFIBOOTMGR'])")
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env).stdout
        self.assertEqual(out.strip(), "False /usr/bin/efibootmgr")

    def test_bootnext_windows(self):
        p = self.run_helper("bootnext", "0000")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.read("next").strip(), "0000")
        self.assertIn("OK BootNext=0000", p.stdout)

    def test_bootnext_lowercase_normalised(self):
        self.use_efi("multi-linux-legacy-format.txt")
        p = self.run_helper("bootnext", "0002")
        self.assertEqual(p.returncode, 0, p.stderr)

    def test_bootnext_invalid_inputs(self):
        for bad in ("12", "00000", "zzzz", "0000;reboot", "-N", "../x"):
            p = self.run_helper("bootnext", bad)
            self.assertEqual(p.returncode, 2, bad)
        self.assertEqual(self.read("calls"), "")

    def test_bootnext_missing_disabled_and_brokenentries(self):
        self.assertEqual(self.run_helper("bootnext", "0009").returncode, 3)
        self.use_efi("broken-entries.txt")
        self.assertEqual(self.run_helper("bootnext", "0008").returncode, 3)   # disabled
        self.assertEqual(self.run_helper("bootnext", "0007").returncode, 3)   # no loader
        self.assertEqual(self.read("calls"), "")

    def test_bootnext_refused_while_updating(self):
        open(os.path.join(self.tmp, "db.lck"), "w").close()
        p = self.run_helper("bootnext", "0000")
        self.assertEqual(p.returncode, 4)
        self.assertIn("update is running", p.stderr)
        self.assertEqual(self.read("calls"), "")

    def test_bootnext_firmware_refuses(self):
        open(os.path.join(self.tmp, "refuse"), "w").close()
        p = self.run_helper("bootnext", "0000")
        self.assertEqual(p.returncode, 6)
        self.assertIn("did not stick", p.stderr)

    def test_clear(self):
        self.assertEqual(self.run_helper("clear-bootnext").stdout.strip(), "OK nothing pending")
        self.run_helper("bootnext", "0000")
        p = self.run_helper("clear-bootnext")
        self.assertEqual(p.stdout.strip(), "OK cleared")
        self.assertEqual(self.read("next").strip(), "")

    def test_grub_once_valid_submenu_entry(self):
        ident = "gnulinux-advanced-1234>gnulinux-linux-lts-advanced-1234"
        p = self.run_helper("grub-once", ident)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.read("grub-calls").strip(), ident)

    def test_grub_once_rejects_unknown_and_malicious(self):
        for bad in ("not-there", "x;rm -rf /", "$(id)", "a" * 300, "gnulinux-simple-1234\nfoo"):
            p = self.run_helper("grub-once", bad)
            self.assertIn(p.returncode, (2, 3), bad)
        self.assertEqual(self.read("grub-calls"), "")

    def test_unknown_commands(self):
        for args in ((), ("reboot",), ("bootnext",), ("bootnext", "0000", "0001"), ("clear-bootnext", "x")):
            self.assertEqual(self.run_helper(*args).returncode, 2, args)


class Packaging(unittest.TestCase):
    def test_polkit_policy(self):
        import xml.etree.ElementTree as ET
        p = os.path.join(ROOT, "profile/airootfs/usr/share/polkit-1/actions/org.oceanos.shift.policy")
        root = ET.parse(p).getroot()
        act = root.find("action")
        self.assertEqual(act.get("id"), "org.oceanos.shift.set-next-boot")
        dflt = act.find("defaults")
        self.assertEqual(dflt.find("allow_any").text, "no")
        self.assertEqual(dflt.find("allow_inactive").text, "no")
        self.assertEqual(dflt.find("allow_active").text, "auth_admin_keep")
        ann = {a.get("key"): a.text for a in act.findall("annotate")}
        self.assertEqual(ann["org.freedesktop.policykit.exec.path"], "/usr/lib/ocean-shift/ocean-shift-helper")

    def test_gui_never_runs_helper_without_pkexec(self):
        with open(os.path.join(ROOT, "profile/airootfs/usr/bin/ocean-shift")) as f:
            src = f.read()
        self.assertIn('["pkexec", HELPER', src)
        self.assertIn("box.setDefaultButton(cancel)", src)
        self.assertNotIn("systemctl reboot", src)

    def test_permissions_declared(self):
        with open(os.path.join(ROOT, "profile/profiledef.sh")) as f:
            src = f.read()
        for path in ("/usr/bin/ocean-shift", "/usr/lib/ocean-shift/ocean-shift-helper"):
            self.assertIn(f'["{path}"]="0:0:755"', src)


if __name__ == "__main__":
    unittest.main(verbosity=2)
