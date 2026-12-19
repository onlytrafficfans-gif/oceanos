"""Matches a Windows installer's file name to an entry in windows-apps.json."""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass

DB = "/usr/share/ocean/helper/windows-apps.json"
WINDOWS_EXT = (".exe", ".msi", ".msix", ".appx", ".bat")
NOISE = {"setup", "installer", "install", "x64", "x86", "win64", "win32", "win", "windows",
         "amd64", "arm64", "full", "online", "offline", "latest", "stub", "64bit", "32bit", "exe", "msi"}


@dataclass
class Match:
    name: str
    kind: str        # installed | store | web | none | unknown
    target: str
    use: str
    note: str


def tokens(filename: str) -> list[str]:
    stem = os.path.basename(filename)
    stem = re.sub(r"\.(exe|msi|msix|appx|bat)$", "", stem, flags=re.I)
    stem = re.sub(r"([a-z])([A-Z])", r"\1 \2", stem)          # camelCase -> words
    words = re.split(r"[^A-Za-z0-9+]+", stem.lower())
    return [w for w in words if w and not re.fullmatch(r"v?\d+(\.\d+)*", w)]


def search_term(filename: str) -> str:
    """Readable name to search the store with, e.g. 'OperaSetup.exe' -> 'opera'."""
    return " ".join(t for t in tokens(filename) if t not in NOISE) or "app"


def load(path: str = DB) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["apps"]


def find(filename: str, apps: list[dict]) -> Match:
    toks = tokens(filename)
    joined = "".join(toks)
    spaced = " ".join(toks)
    for a in apps:
        for m in a["match"]:
            m = m.lower()
            if (" " in m and m in spaced) or m in toks or (len(m) >= 6 and m.replace(" ", "") in joined):
                return Match(a["name"], a["kind"], a["target"], a["use"], a["note"])
    return Match(search_term(filename), "unknown", search_term(filename), "",
                 "Ocean Helper doesn't know this app yet. Look for a Linux version in Ocean Store, "
                 "or try the Windows version with Wine. Many Windows apps work with Wine; some do not.")
