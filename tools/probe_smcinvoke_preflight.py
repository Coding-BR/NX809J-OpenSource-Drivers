#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only verification of the active baseline and SMCInvoke providers."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import subprocess

from elftools.elf.elffile import ELFFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("adb", "stock-dir", "baseline-record"):
        parser.add_argument("--" + name, type=Path, required=True)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--vendor-tree", type=Path)
    target.add_argument("--live-target", action="store_true",
                        help="Hash the installed module over ADB without extracting an image")
    a = parser.parse_args()

    def shell(command):
        return subprocess.check_output([str(a.adb), "shell", "su", "-c",
                                        shlex.quote(command)], text=True).replace("\r", "").strip()

    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    baseline = json.loads(a.baseline_record.read_text())
    if baseline["status"] == "PASS_BOOT_IDENTITY_AND_REGISTRATION":
        expected = baseline["values"]
    elif baseline["status"] == "PASS_IDENTITY_AND_REGISTRATION":
        assert all(baseline["checks"].values())
        expected = dict(baseline["properties"],
                        vendor=baseline["hashes"]["vendor_dlkm_a"],
                        vbmeta=baseline["hashes"]["vbmeta_a"])
    else:
        raise ValueError("Verified active device baseline required")
    properties = shell("""set -e
echo model=$(getprop ro.product.model)
echo kernel=$(uname -r)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo selinux=$(getenforce)
echo vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)
echo vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)
echo update=$(snapshotctl dump 2>/dev/null | grep 'Update state:' | cut -d ':' -f 2 | tr -d ' ')
""")
    props = dict(line.split("=", 1) for line in properties.splitlines() if "=" in line)
    for key in ("model", "kernel", "slot", "boot", "selinux", "vendor", "vbmeta"):
        assert props[key] == expected[key], (key, props.get(key), expected.get(key))
    assert props["update"] == "none", props
    providers = {}
    for module, filename in (("smcinvoke_dlkm", "smcinvoke_dlkm.ko"),
                             ("si_core_module", "si_core_module.ko"),
                             ("mem_object", "mem_object.ko"),
                             ("qseecom_proxy", "qseecom_proxy.ko"),
                             ("qcom_scm", "qcom-scm.ko")):
        path = a.stock_dir / filename
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            note = elf.get_section_by_name(".note.gnu.build-id").data()
        live = bytes.fromhex(shell(f"od -An -tx1 /sys/module/{module}/notes/.note.gnu.build-id"))
        state = shell(f"cat /sys/module/{module}/initstate")
        assert live == note and state == "live", (module, live.hex(), note.hex(), state)
        providers[module] = {"stock_sha256": digest(path), "build_id": note[16:].hex(), "state": state}
    if a.live_target:
        data = subprocess.check_output([str(a.adb), "exec-out", "cat",
                                        "/vendor_dlkm/lib/modules/smcinvoke_dlkm.ko"])
        target_hash = hashlib.sha256(data).hexdigest()
    else:
        target_hash = digest(a.vendor_tree / "lib/modules/smcinvoke_dlkm.ko")
    assert target_hash == providers["smcinvoke_dlkm"]["stock_sha256"]
    providers["smcinvoke_dlkm"]["holders"] = sorted(
        filter(None, shell("ls /sys/module/smcinvoke_dlkm/holders").splitlines()))
    print(json.dumps({"scope": "Read-only device and stock-provider identity check",
                      "properties": props, "providers": providers,
                      "target_file_matches_baseline": True}, indent=2))


if __name__ == "__main__":
    main()
