"""Older-hardware support: the GPU picker loads nouveau only for NVIDIA cards
that nvidia-open cannot drive, and printer/scanner/fingerprint packages ship."""
import os, subprocess, tempfile, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..", "profile", "airootfs")
PICKER = os.path.join(ROOT, "usr/lib/ocean/nouveau-if-older-nvidia")


def read(*p):
    with open(os.path.join(ROOT, *p)) as f:
        return f.read()


def picker(devices):
    """Run the picker against a fake /sys; returns 'load' or 'skip'."""
    t = tempfile.mkdtemp()
    for i, (vendor, cls, dev) in enumerate(devices):
        d = os.path.join(t, f"0000:0{i}:00.0")
        os.makedirs(d)
        for name, val in (("vendor", vendor), ("class", cls), ("device", dev)):
            with open(os.path.join(d, name), "w") as f:
                f.write(val + "\n")
    src = read("usr/lib/ocean/nouveau-if-older-nvidia")
    src = src.replace("/sys/bus/pci/devices", t).replace(
        'exec /usr/bin/modprobe --ignore-install nouveau "$@"', "echo load")
    out = subprocess.run(["sh", "-c", src], capture_output=True, text=True, check=True).stdout.strip()
    return out or "skip"


class Gpu(unittest.TestCase):
    def test_older_nvidia_gets_nouveau(self):
        for dev in ("0x1c03", "0x1b80", "0x13c2", "0x1187", "0x0fc6"):   # GTX 1060/1080/970/760/650
            self.assertEqual(picker([("0x10de", "0x030000", dev)]), "load", dev)

    def test_newer_nvidia_keeps_nvidia_open(self):
        for dev in ("0x1f82", "0x2184", "0x2503", "0x2684", "0x2b85"):   # GTX 1650/1660, RTX 3060/4090/50xx
            self.assertEqual(picker([("0x10de", "0x030000", dev)]), "skip", dev)

    def test_nvidia_audio_function_ignored(self):
        self.assertEqual(picker([("0x10de", "0x030000", "0x13c2"), ("0x10de", "0x040300", "0x2aba")]), "load")

    def test_wiring(self):
        self.assertTrue(os.access(PICKER, os.X_OK))
        self.assertNotIn("blacklist nouveau", read("etc/modprobe.d/nvidia-utils.conf"))
        self.assertIn("install nouveau /usr/lib/ocean/nouveau-if-older-nvidia", read("etc/modprobe.d/ocean-gpu.conf"))
        self.assertIn("nouveau-if-older-nvidia", read("etc/mkinitcpio.conf.d/ocean-gpu.conf"))
        self.assertIn("nouveau-if-older-nvidia", read("..", "profiledef.sh"))


class Packages(unittest.TestCase):
    def test_old_and_everyday_hardware(self):
        pk = set(read("..", "packages.x86_64").split())
        for name in ("linux-firmware", "sof-firmware", "bluez", "bluez-utils", "cups", "gutenprint",
                     "foomatic-db", "hplip", "ipp-usb", "sane", "sane-airscan", "skanpage", "fprintd",
                     "intel-media-driver", "libva-intel-driver", "mesa", "nvidia-open-dkms"):
            self.assertIn(name, pk)


if __name__ == "__main__":
    unittest.main()
