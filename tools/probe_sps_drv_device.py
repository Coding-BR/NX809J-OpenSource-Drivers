#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only SPS trial identity and active-consumer check."""
import argparse
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    image = json.loads((ROOT / "validation/sps-drv-image-preflight.json").read_text())
    signed = json.loads((ROOT / "validation/sps-drv-signed-trial.json").read_text())
    before = json.loads((ROOT / "validation/sps-drv-live-preflight.json").read_text())

    def read(*cmd):
        return subprocess.check_output([args.adb, "exec-out", *cmd], timeout=120)

    def value(*cmd):
        return read(*cmd).decode().strip()

    mode = "baseline" if args.baseline else "trial"
    expected = image[mode]
    props = {"model": value("getprop", "ro.product.model"),
             "kernel": value("uname", "-r"),
             "slot": value("getprop", "ro.boot.slot_suffix"),
             "boot": value("getprop", "sys.boot_completed"),
             "selinux": value("getenforce")}
    hashes = {}
    for key, path in (("vendor_dlkm_a", "/dev/block/mapper/vendor_dlkm_a"),
                      ("vbmeta_a", "/dev/block/by-name/vbmeta_a"),
                      ("module", "/vendor_dlkm/lib/modules/sps_drv.ko")):
        hashes[key] = value("sha256sum", path).split()[0]
    checks = {"model": props["model"] == before["model"],
              "kernel": props["kernel"] == before["kernel"],
              "slot": props["slot"] == "_a", "boot": props["boot"] == "1",
              "selinux": props["selinux"] == "Enforcing",
              "module": hashes["module"] == signed["stock_sha256" if args.baseline else "candidate_signed_sha256"]}
    checks.update({key: hashes[key] == expected[key] for key in ("vendor_dlkm_a", "vbmeta_a")})
    ids = {}
    for name in ("sps_drv", "qcom_ipc_logging", "qce50_dlkm"):
        note = read("cat", f"/sys/module/{name}/notes/.note.gnu.build-id")
        valid = len(note) == 36 and note[:16].hex() == "040000001400000003000000474e5500"
        ids[name] = note[16:].hex() if valid else ""
        expected_id = (signed["candidate_build_id"] if name == "sps_drv" and not args.baseline
                       else before["modules"][name]["build_id"])
        checks[name] = valid and ids[name] == expected_id and value("cat", f"/sys/module/{name}/initstate") == "live"
    holders = value("ls", "/sys/module/sps_drv/holders").splitlines()
    checks["consumer"] = "qce50_dlkm" in holders
    result = {"status": "PASS_IDENTITY_AND_REGISTRATION" if all(checks.values()) else "FAIL",
              "mode": mode, "properties": props, "hashes": hashes, "build_ids": ids,
              "holders": holders, "checks": checks,
              "limits": ["Identity and registration do not prove hardware crypto or suspend/resume."]}
    print(json.dumps(result, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
