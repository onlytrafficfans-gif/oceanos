#!/usr/bin/env bash
# Boots the newest ISO in a virtual machine (needs: qemu, edk2-ovmf).
#   ./test-in-vm.sh          -> UEFI boot (like modern PCs)
#   ./test-in-vm.sh bios     -> old BIOS boot
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
ISO="$(ls -t out/*.iso | head -n1)"
[[ -f disk.qcow2 ]] || qemu-img create -f qcow2 disk.qcow2 60G
FW=()
if [[ "${1:-uefi}" != "bios" ]]; then
    cp -n /usr/share/edk2/x64/OVMF_VARS.4m.fd ./ovmf_vars.fd 2>/dev/null || true
    FW=(-drive if=pflash,format=raw,readonly=on,file=/usr/share/edk2/x64/OVMF_CODE.4m.fd
        -drive if=pflash,format=raw,file=./ovmf_vars.fd)
fi
qemu-system-x86_64 -enable-kvm -machine q35 -cpu host -smp 4 -m 8G \
    "${FW[@]}" \
    -device virtio-vga-gl -display gtk,gl=on \
    -drive file=disk.qcow2,if=virtio \
    -cdrom "$ISO" -boot menu=on \
    -nic user,model=virtio-net-pci -audiodev pipewire,id=snd -device ich9-intel-hda -device hda-output,audiodev=snd
