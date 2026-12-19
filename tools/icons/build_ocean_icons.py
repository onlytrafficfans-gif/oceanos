#!/usr/bin/env python3
"""Build the Ocean and Ocean-Light icon themes from Colloid (GPL-3.0).

Colloid (https://github.com/vinceliuice/Colloid-icon-theme) is pinned to the
commit below. This script copies its SVG data and recolours it; it does not
run Colloid's own installer. It reproduces what that installer does for a
tinted Light/Dark pair, with Ocean's folder colour.

Usage:
  git clone https://github.com/vinceliuice/Colloid-icon-theme /tmp/colloid-src
  git -C /tmp/colloid-src checkout <COMMIT>
  python3 tools/icons/build_ocean_icons.py /tmp/colloid-src [--folder '#d1a64c']
"""
import argparse
import os
import shutil
import subprocess
import sys

COMMIT = "ceac6608ecd0e40025cbc2ebbd32bf0e0f4ebc6a"
FOLDER_COLORS = {"silver": "#aab2bc", "gold": "#d1a64c", "graphite": "#4b5058"}
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ICONS = os.path.join(ROOT, "profile/airootfs/usr/share/icons")
CTX = ["actions", "apps", "categories", "devices", "emblems", "mimetypes", "places", "status"]


def copytree(src, dst):
    """Merge-copy like `cp -r`: later files replace earlier ones, symlinks stay symlinks."""
    for dirpath, dirnames, filenames in os.walk(src):
        rel = os.path.relpath(dirpath, src)
        out = os.path.normpath(os.path.join(dst, rel))
        os.makedirs(out, exist_ok=True)
        for n in filenames + [d for d in dirnames if os.path.islink(os.path.join(dirpath, d))]:
            s, t = os.path.join(dirpath, n), os.path.join(out, n)
            if os.path.lexists(t):
                if os.path.isdir(t) and not os.path.islink(t):
                    shutil.rmtree(t)
                else:
                    os.unlink(t)
            if os.path.islink(s):
                os.symlink(os.readlink(s), t)
            else:
                shutil.copy2(s, t)


def sub_in(files, old, new):
    for f in files:
        if os.path.islink(f) or not f.endswith(".svg"):
            continue
        with open(f, encoding="utf-8") as fh:
            s = fh.read()
        if old in s:
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(s.replace(old, new))


def svgs(*dirs):
    for d in dirs:
        if os.path.isdir(d):
            for n in os.listdir(d):
                yield os.path.join(d, n)


def index(src, name, comment, inherits):
    with open(os.path.join(src, "src/index.theme"), encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    out = []
    for ln in lines:
        if ln.startswith("Name="):
            ln = f"Name={name}"
        elif ln.startswith("Comment="):
            ln = f"Comment={comment}"
        elif ln.startswith("Inherits="):
            ln = f"Inherits={inherits}"
        elif ln.startswith("ScaledDirectories="):
            continue          # no @2x/@3x links: Qt scales SVGs itself
        out.append(ln)
    return "\n".join(out) + "\n"


def build(src, color):
    light = os.path.join(ICONS, "Ocean-Light")
    dark = os.path.join(ICONS, "Ocean")
    for d in (light, dark, os.path.join(ICONS, "Ocean-Base")):
        shutil.rmtree(d, ignore_errors=True)

    # ---- Light: full copy
    os.makedirs(light)
    for c in CTX:
        copytree(os.path.join(src, "src", c), os.path.join(light, c))
    places = os.path.join(light, "places/scalable")
    for f in svgs(os.path.join(src, "notint")):
        shutil.copy(f, places)
    sub_in(svgs(places), "#60c0f0", color)
    sub_in(svgs(os.path.join(light, "apps/scalable")), "#60c0f0", color)
    copytree(os.path.join(src, "links"), light)

    # ---- Dark: own copies of the small/symbolic sizes (light glyphs),
    # links to Light for the large full-colour sizes.
    os.makedirs(dark)
    copytree(os.path.join(src, "src/actions"), os.path.join(dark, "actions"))
    plan = {"apps": ["22", "symbolic"], "categories": ["22", "symbolic"], "emblems": ["symbolic"],
            "mimetypes": ["symbolic"], "devices": ["16", "22", "24", "32", "symbolic"],
            "places": ["16", "22", "24", "scalable", "symbolic"], "status": ["16", "22", "24", "32", "symbolic"]}
    for c, sizes in plan.items():
        for s in sizes:
            copytree(os.path.join(src, "src", c, s), os.path.join(dark, c, s))
    dplaces = os.path.join(dark, "places/scalable")
    for f in svgs(os.path.join(src, "dark")):
        shutil.copy(f, dplaces)
    for c in ("actions", "devices", "places", "status"):
        for s in ("16", "22", "24"):
            sub_in(svgs(os.path.join(dark, c, s)), "#363636", "#dedede")
    for c in ("actions", "devices", "status"):
        sub_in(svgs(os.path.join(dark, c, "32")), "#363636", "#dedede")
    sub_in(svgs(os.path.join(dark, "apps/22"), os.path.join(dark, "categories/22")), "#363636", "#dedede")
    for c in CTX:
        sub_in(svgs(os.path.join(dark, c, "symbolic")), "#363636", "#dedede")
    for f in svgs(os.path.join(src, "notint")):
        shutil.copy(f, dplaces)
    sub_in(svgs(dplaces), "#60c0f0", color)
    for c, sizes in {"actions": ["16", "22", "24", "32", "symbolic"], **plan}.items():
        for s in sizes:
            p = os.path.join(src, "links", c, s)
            if os.path.isdir(p):
                copytree(p, os.path.join(dark, c, s))
    for c, s in (("apps", "scalable"), ("devices", "scalable"), ("categories", "32"),
                 ("emblems", "16"), ("emblems", "22"), ("mimetypes", "scalable")):
        os.makedirs(os.path.join(dark, c), exist_ok=True)
        os.symlink(f"../../Ocean-Light/{c}/{s}", os.path.join(dark, c, s))

    # Upstream ships a few links whose target does not exist; drop them.
    for top in (light, dark):
        for dp, dn, fn in os.walk(top):
            for n in fn:
                f = os.path.join(dp, n)
                if os.path.islink(f) and not os.path.exists(f):
                    os.unlink(f)

    with open(os.path.join(light, "index.theme"), "w") as fh:
        fh.write(index(src, "Ocean Light", "Ocean OS icons (light), based on Colloid", "breeze,hicolor"))
    with open(os.path.join(dark, "index.theme"), "w") as fh:
        fh.write(index(src, "Ocean", "Ocean OS icons (dark), based on Colloid", "breeze-dark,hicolor"))

    # Licence and provenance travel with the icons (GPL-3.0).
    doc = os.path.join(ROOT, "profile/airootfs/usr/share/licenses/ocean-icons")
    os.makedirs(doc, exist_ok=True)
    shutil.copy(os.path.join(src, "LICENSE"), os.path.join(doc, "LICENSE"))
    with open(os.path.join(doc, "README"), "w") as fh:
        fh.write("The Ocean and Ocean-Light icon themes are Colloid icon theme by Vince Liuice\n"
                 f"(https://github.com/vinceliuice/Colloid-icon-theme, commit {COMMIT}),\n"
                 f"GPL-3.0, with folder and accent colour changed to {color} for Ocean OS.\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("colloid_src")
    ap.add_argument("--folder", default="gold", help="silver, gold, graphite or a #hex colour")
    a = ap.parse_args()
    head = subprocess.run(["git", "-C", a.colloid_src, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != COMMIT:
        sys.exit(f"Colloid checkout is at {head or 'unknown'}, expected pinned {COMMIT}")
    color = FOLDER_COLORS.get(a.folder, a.folder)
    build(a.colloid_src, color)
    n = sum(len(f) for _, _, f in os.walk(os.path.join(ICONS, "Ocean-Light")))
    print(f"built Ocean / Ocean-Light with folder colour {color}: {n} entries in Ocean-Light")


if __name__ == "__main__":
    main()
