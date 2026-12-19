#!/usr/bin/env python3
"""Static checks for the Ocean OS archiso profile.

Runs anywhere (no Arch needed). Exit code 1 if any FAIL.
Usage: python3 tests/lint_profile.py [path-to-repo]
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
PROFILE = ROOT / "profile"
AIR = PROFILE / "airootfs"
results = []


def rec(status, check, detail=""):
    results.append((status, check, detail))


# 1. relative symlinks inside airootfs must resolve inside airootfs
for p in AIR.rglob("*"):
    if p.is_symlink():
        tgt = os.readlink(p)
        if not tgt.startswith("/"):
            if not (p.parent / tgt).exists():
                rec("FAIL", "symlink", f"{p.relative_to(PROFILE)} -> {tgt} (target missing)")

# 2. file_permissions entries point at real files
pdef = (PROFILE / "profiledef.sh").read_text()
made_by_build = set(re.findall(r"mkdir -p profile/airootfs(/\S+)", (PROFILE.parent / "build.sh").read_text()))
for path in re.findall(r'\["(/[^"]+)"\]=', pdef):
    if not (AIR / path.lstrip("/")).exists() and path not in made_by_build:
        rec("FAIL", "file_permissions", f"{path} listed but not in airootfs")

# 3. every executable we ship parses
for d in ("usr/local/bin", "usr/bin"):
    for f in [x for x in (AIR / d).glob("*") if x.is_file()]:
        head = f.read_text(errors="ignore").splitlines()[0] if f.stat().st_size else ""
        if "python" in head:
            r = subprocess.run([sys.executable, "-c", "import ast,sys; ast.parse(open(sys.argv[1]).read())", str(f)], capture_output=True, text=True)
        else:
            r = subprocess.run(["bash", "-n", str(f)], capture_output=True, text=True)
        if r.returncode:
            rec("FAIL", "syntax", f"{f.relative_to(PROFILE)}: {r.stderr.strip()[:200]}")
for f in list(ROOT.glob("*.sh")) + [PROFILE / "profiledef.sh"]:
    r = subprocess.run(["bash", "-n", str(f)], capture_output=True, text=True)
    if r.returncode:
        rec("FAIL", "syntax", f"{f.name}: {r.stderr.strip()[:200]}")

# 4. YAML / JSON parse
try:
    import yaml
    for f in list((AIR / "etc/calamares").rglob("*.conf")) + list((AIR / "etc/calamares").rglob("*.desc")):
        try:
            yaml.safe_load(f.read_text())
        except Exception as e:  # noqa: BLE001
            rec("FAIL", "yaml", f"{f.relative_to(PROFILE)}: {e}")
    for f in (ROOT / ".github").rglob("*.yml"):
        yaml.safe_load(f.read_text())
except ImportError:
    rec("WARN", "yaml", "PyYAML not installed, YAML not checked")
for f in AIR.rglob("*.json"):
    try:
        json.loads(f.read_text())
    except Exception as e:  # noqa: BLE001
        rec("FAIL", "json", f"{f.relative_to(PROFILE)}: {e}")

# 5. Calamares: every exec/show module has a config (or is config-free)
NO_CONF_OK = {"summary", "finished", "hwclock", "umount", "localecfg", "networkcfg", "machineid"}
try:
    import yaml
    s = yaml.safe_load((AIR / "etc/calamares/settings.conf").read_text())
    inst = {i["id"]: i for i in s.get("instances", [])}
    for step in s["sequence"]:
        for mods in step.values():
            for m in mods:
                if "@" in m:
                    mod, iid = m.split("@")
                    conf = inst.get(iid, {}).get("config", f"{mod}.conf")
                else:
                    mod, conf = m, f"{m}.conf"
                if not (AIR / "etc/calamares/modules" / conf).exists() and mod not in NO_CONF_OK:
                    rec("WARN", "calamares", f"module {m}: no {conf} (upstream default used)")
except Exception as e:  # noqa: BLE001
    rec("FAIL", "calamares", str(e))

# 6. .desktop Exec targets we own must exist
for f in [x for x in AIR.rglob("*.desktop") if x.is_file()]:
    m = re.search(r"^Exec=(\S+)", f.read_text(), re.M)
    if m:
        cmd = m.group(1)
        if cmd.startswith(("ocean-", "/usr/local/bin/ocean")):
            name = Path(cmd).name
            if not any((AIR / d / name).exists() for d in ("usr/bin", "usr/local/bin")):
                rec("FAIL", "desktop", f"{f.relative_to(PROFILE)}: Exec {cmd} not shipped")

# 7. leftovers from the old name
for f in AIR.rglob("*"):
    if f.is_file() and not f.is_symlink() and f.suffix not in (".png", ".jpg"):
        try:
            if re.search(r"\bnova\b", f.read_text(errors="ignore"), re.I):
                rec("FAIL", "branding", f"'nova' still in {f.relative_to(PROFILE)}")
        except OSError:
            pass
    if f.is_symlink() and "nova" in os.readlink(f):
        rec("FAIL", "branding", f"symlink {f.relative_to(PROFILE)} -> {os.readlink(f)}")

# 8. package list sanity: duplicates
pk = [l.strip() for l in (PROFILE / "packages.x86_64").read_text().splitlines() if l.strip() and not l.startswith("#")]
dups = {p for p in pk if pk.count(p) > 1}
if dups:
    rec("FAIL", "packages", f"duplicates: {sorted(dups)}")

fails = [r for r in results if r[0] == "FAIL"]
for st, c, d in results:
    print(f"{st:5} {c:16} {d}")
print(f"\n{len(fails)} FAIL, {len(results) - len(fails)} WARN, {len(pk)} packages checked")
sys.exit(1 if fails else 0)
