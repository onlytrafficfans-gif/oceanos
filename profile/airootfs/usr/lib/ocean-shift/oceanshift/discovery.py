"""Ocean Shift - read-only discovery of bootable operating systems.

Sources (all read-only, no mounting, no root needed):
  * UEFI boot entries   via `efibootmgr -v` (reads efivarfs)
  * GRUB menu entries   via /boot/grub/grub.cfg when readable (BIOS systems)
  * Virtual machines    via `virsh list --all` (libvirt session + system)
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from dataclasses import dataclass, field

# Known EFI loader paths -> (os id, display name). Lower-case matching.
LOADER_SIGNATURES = [
    (r"\\efi\\microsoft\\boot\\bootmgfw\.efi", "windows", "Windows"),
    (r"\\efi\\ubuntu\\", "ubuntu", "Ubuntu"),
    (r"\\efi\\fedora\\", "fedora", "Fedora"),
    (r"\\efi\\debian\\", "debian", "Debian"),
    (r"\\efi\\opensuse\\", "opensuse", "openSUSE"),
    (r"\\efi\\pop\\|\\efi\\pop_os", "pop", "Pop!_OS"),
    (r"\\efi\\manjaro\\", "manjaro", "Manjaro"),
    (r"\\efi\\endeavouros\\", "endeavouros", "EndeavourOS"),
    (r"\\efi\\arch\\|\\efi\\archlinux\\", "arch", "Arch Linux"),
    (r"\\efi\\ocean\\", "ocean", "Ocean OS"),
    (r"\\efi\\systemd\\systemd-boot", "linux", "Linux (systemd-boot)"),
    (r"\\efi\\refind\\", "refind", "rEFInd"),
]
LABEL_SIGNATURES = [
    (r"windows", "windows", "Windows"),
    (r"ubuntu", "ubuntu", "Ubuntu"),
    (r"linux ?mint|mint", "mint", "Linux Mint"),
    (r"fedora", "fedora", "Fedora"),
    (r"debian", "debian", "Debian"),
    (r"opensuse", "opensuse", "openSUSE"),
    (r"pop!?_?os", "pop", "Pop!_OS"),
    (r"ocean", "ocean", "Ocean OS"),
    (r"arch", "arch", "Arch Linux"),
]
# Firmware / device entries that are not installed operating systems.
NON_OS_LABEL = re.compile(
    r"(uefi shell|efi shell|pxe|network|ipv4|ipv6|http boot|setup|bios|"
    r"diagnostic|boot menu|onboard nic|usb|cd/dvd|cdrom|floppy|removable)",
    re.I,
)


@dataclass
class Target:
    """Something Ocean Shift can switch to."""
    kind: str            # "uefi" | "grub" | "vm" | "recovery"
    ident: str           # boot number (hex), grub entry id, or VM name
    name: str            # what the user sees
    os_id: str           # icon key: windows, ubuntu, fedora, ocean, vm, recovery ...
    detail: str = ""     # loader path / VM state / note
    current: bool = False
    available: bool = True
    reason: str = ""     # why not available
    extra: dict = field(default_factory=dict)


def _run(cmd: list[str], timeout: int = 10) -> tuple[int, str]:
    if not shutil.which(cmd[0]):
        return 127, ""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""


def _read(path: str) -> str:
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def is_uefi() -> bool:
    return os.path.isdir("/sys/firmware/efi")


# --------------------------------------------------------------- UEFI
_ENTRY = re.compile(r"^Boot([0-9A-Fa-f]{4})(\*?)\s+(.*)$")


def parse_efibootmgr(text: str) -> dict:
    """Parse `efibootmgr -v` output into a dict. Pure function (unit-tested)."""
    out = {"current": None, "next": None, "order": [], "entries": []}
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("BootCurrent:"):
            out["current"] = line.split(":", 1)[1].strip().upper() or None
        elif line.startswith("BootNext:"):
            out["next"] = line.split(":", 1)[1].strip().upper() or None
        elif line.startswith("BootOrder:"):
            out["order"] = [x.strip().upper() for x in line.split(":", 1)[1].split(",") if x.strip()]
        else:
            m = _ENTRY.match(line)
            if not m:
                continue
            num, active, rest = m.group(1).upper(), m.group(2) == "*", m.group(3)
            # label and device path are separated by a TAB (newer efibootmgr) or
            # by the start of a device path like HD(/PciRoot(/VenHw(
            parts = rest.split("\t", 1)
            if len(parts) == 2:
                label, path = parts[0].strip(), parts[1].strip()
            else:
                mm = re.search(r"\s(HD\(|PciRoot\(|VenHw\(|BBS\(|FvVol\(|FvFile\(|MAC\()", rest)
                label = rest[: mm.start()].strip() if mm else rest.strip()
                path = rest[mm.start():].strip() if mm else ""
            loader = ""
            fm = re.search(r"File\(([^)]*)\)", path)
            if fm:
                loader = fm.group(1)
            elif re.search(r"\\EFI\\", path, re.I):
                loader = re.search(r"(\\EFI\\\S+)", path, re.I).group(1)
            out["entries"].append({"num": num, "active": active, "label": label,
                                   "path": path, "loader": loader})
    return out


def classify(label: str, loader: str) -> tuple[str, str]:
    lo = loader.lower()
    for pat, os_id, name in LOADER_SIGNATURES:
        if re.search(pat, lo):
            return os_id, name
    for pat, os_id, name in LABEL_SIGNATURES:
        if re.search(pat, label, re.I):
            return os_id, name
    return "unknown", label or "Unknown system"


def uefi_targets(efi_text: str | None = None) -> list[Target]:
    if efi_text is None:
        code, efi_text = _run(["efibootmgr", "-v"])
        if code != 0:
            return []
    data = parse_efibootmgr(efi_text)
    targets: list[Target] = []
    for e in data["entries"]:
        if NON_OS_LABEL.search(e["label"]) and not e["loader"]:
            continue  # firmware device entry, not an installed OS
        if NON_OS_LABEL.search(e["label"]) and "microsoft" not in e["loader"].lower():
            continue
        os_id, generic = classify(e["label"], e["loader"])
        if not e["loader"] and os_id == "unknown":
            continue
        t = Target(kind="uefi", ident=e["num"], name=e["label"] or generic,
                   os_id=os_id, detail=e["loader"] or e["path"],
                   current=(e["num"] == data["current"]))
        if not e["active"]:
            t.available, t.reason = False, "This boot entry is turned off in the firmware."
        elif not e["loader"]:
            t.available, t.reason = False, "The boot entry has no loader file, it may be broken."
        targets.append(t)
    # Hide duplicate Ocean entries except the one we booted from
    return targets


# --------------------------------------------------------------- GRUB (BIOS)
def parse_grub_cfg(text: str) -> list[dict]:
    """Menu entries from grub.cfg, including one level of submenu.

    Arch's grub-mkconfig puts extra kernels (e.g. linux-lts) inside the
    "Advanced options" submenu; grub-reboot addresses those as
    "<submenu id>><entry id>", which is the id returned here.
    """
    entries = []
    depth = 0
    submenu = None          # (id, depth at which it opened)
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r"(menuentry|submenu)\s+(['\"])(.+?)\2(.*)\{", s)
        if m:
            idm = re.search(r"\$menuentry_id_option\s+'([^']+)'", m.group(4))
            ident = idm.group(1) if idm else m.group(3)
            if m.group(1) == "submenu" and depth == 0:
                submenu = (ident, depth)
            elif m.group(1) == "menuentry":
                if depth == 0:
                    entries.append({"title": m.group(3), "id": ident, "submenu": None})
                elif submenu and depth == 1:
                    entries.append({"title": m.group(3), "id": f"{submenu[0]}>{ident}",
                                    "submenu": submenu[0]})
        depth += s.count("{") - s.count("}")
        depth = max(depth, 0)
        if depth == 0:
            submenu = None
    return entries


def grub_targets(cfg_path: str = "/boot/grub/grub.cfg") -> list[Target]:
    try:
        text = _read(cfg_path)
    except OSError:
        return []
    out = []
    for e in parse_grub_cfg(text):
        if e["submenu"]:
            continue
        title = e["title"]
        if re.search(r"memtest|uefi firmware|snapshot", title, re.I):
            continue
        os_id, _ = classify(title, "")
        out.append(Target(kind="grub", ident=e["id"], name=title, os_id=os_id,
                          detail="GRUB menu entry", current=(os_id == "ocean" and "lts" not in title.lower())))
    return out


def recovery_target(grub_text: str | None = None) -> Target:
    """Boot once into the known-good LTS kernel (requires GRUB_DEFAULT=saved)."""
    if grub_text is None:
        try:
            grub_text = _read("/boot/grub/grub.cfg")
        except OSError:
            grub_text = ""
    for e in parse_grub_cfg(grub_text):
        if "linux-lts" in e["title"].lower() and "fallback" not in e["title"].lower():
            return Target(kind="recovery", ident=e["id"], name="Ocean OS - Safe mode",
                          os_id="recovery", detail=e["title"])
    return Target(kind="recovery", ident="", name="Ocean OS - Safe mode", os_id="recovery",
                  available=False,
                  reason="No fallback (LTS) kernel entry was found in the boot menu.")


# --------------------------------------------------------------- VMs
def vm_targets() -> list[Target]:
    out = []
    for uri in ("qemu:///session", "qemu:///system"):
        code, text = _run(["virsh", "-c", uri, "list", "--all", "--name"])
        if code != 0:
            continue
        for name in [x.strip() for x in text.splitlines() if x.strip()]:
            _, st = _run(["virsh", "-c", uri, "domstate", name])
            os_id, _ = classify(name, "")
            out.append(Target(kind="vm", ident=name, name=name,
                              os_id=os_id if os_id != "unknown" else "vm",
                              detail=f"Virtual machine ({st.strip() or 'unknown state'})",
                              extra={"uri": uri}))
    return out


def discover() -> list[Target]:
    targets: list[Target] = []
    if is_uefi():
        targets += uefi_targets()
    else:
        targets += [t for t in grub_targets() if t.os_id != "ocean"]
    targets.append(recovery_target())
    targets += vm_targets()
    return targets
