#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prepare an offline SCMI client vendor_boot and vbmeta trial. Never accesses a device."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from prepare_smcinvoke_boot_trial import (sha, load_avb, parse, descriptor,
                                          key_bytes, verify_boot_hash)
from vendor_boot_ramdisk import read, decompress, compress, unique, replace

ROOT = Path(__file__).resolve().parents[1]
BASE_BOOT = "51e0280a7cea550178ba96e1081249ebaee467a718377b51d3c0fdffa0e6fd26"
BASE_VBMETA = "cf2326dfa97f8f3b5255c895b250ef91d7bbf20b4e9b69947e010422d1bfcbfd"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("vendor-boot", "baseline-vbmeta", "candidate", "avbtool", "avb-key", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    record = json.loads((ROOT / "validation/qcom-scmi-client-candidate-20270102.json").read_text())
    for path, expected in ((a.vendor_boot, BASE_BOOT), (a.baseline_vbmeta, BASE_VBMETA),
                           (a.candidate, record["candidate_signed_sha256"])):
        if sha(path) != expected:
            raise ValueError("Input differs from verified record: " + path.name)
    if a.output.exists():
        raise ValueError("Output must be a new directory")
    avb = load_avb(a.avbtool)
    footer, _, boot_ds, _ = parse(avb, a.vendor_boot)
    _, old_h, old_ds, old_blob = parse(avb, a.baseline_vbmeta, True)
    boot_desc = descriptor(boot_ds, "vendor_boot")
    if not footer or not isinstance(boot_desc, avb.AvbHashDescriptor) or boot_desc.flags:
        raise ValueError("Unsupported vendor_boot descriptor")
    if footer.original_image_size != boot_desc.image_size or boot_desc.encode() != descriptor(old_ds, "vendor_boot").encode():
        raise ValueError("Baseline vendor_boot descriptor mismatch")
    verify_boot_hash(a.vendor_boot, boot_desc)
    boot = read(a.vendor_boot, footer.original_image_size)
    archive = decompress(boot.ramdisk)
    name = "lib/modules/qcom_scmi_client.ko"
    entry = unique(archive, name)
    if hashlib.sha256(archive[entry.start:entry.end]).hexdigest() != record["stock_sha256"]:
        raise ValueError("Unexpected original SCMI client module")
    updated = replace(archive, name, a.candidate.read_bytes())
    payload = boot.rebuild(compress(updated))
    out = a.output.resolve()
    out.mkdir(parents=True)
    test, recovery = out / "test", out / "recovery"
    test.mkdir()
    recovery.mkdir()
    shutil.copyfile(a.vendor_boot, recovery / "vendor_boot.img")
    shutil.copyfile(a.baseline_vbmeta, recovery / "vbmeta.img")
    raw = out / "boot-payload.tmp"
    raw.write_bytes(payload)
    desc_image = out / "boot-descriptor.vbmeta"
    tool = [sys.executable, str(a.avbtool)]
    common = ["--partition_size", str(a.vendor_boot.stat().st_size), "--partition_name", "vendor_boot",
              "--hash_algorithm", boot_desc.hash_algorithm, "--salt", boot_desc.salt.hex()]
    subprocess.run(tool + ["add_hash_footer", "--image", str(raw)] + common
                   + ["--do_not_append_vbmeta_image", "--output_vbmeta_image", str(desc_image)], check=True)
    image = test / "vendor_boot.img"
    shutil.copyfile(raw, image)
    props = []
    for d in boot_ds:
        if isinstance(d, avb.AvbPropertyDescriptor):
            props += ["--prop", d.key + ":" + d.value.decode("utf-8")]
        elif not isinstance(d, avb.AvbHashDescriptor):
            raise ValueError("Unsupported boot footer descriptor")
    subprocess.run(tool + ["add_hash_footer", "--image", str(image)] + common + props, check=True)
    subprocess.run(tool + ["make_vbmeta_image", "--output", str(test / "vbmeta.img"),
                            "--padding_size", str(a.baseline_vbmeta.stat().st_size),
                            "--algorithm", "SHA256_RSA4096", "--key", str(a.avb_key),
                            "--include_descriptors_from_image", str(a.baseline_vbmeta),
                            "--include_descriptors_from_image", str(desc_image)], check=True)
    new_footer, _, new_boot_ds, _ = parse(avb, image)
    _, new_h, new_ds, new_blob = parse(avb, test / "vbmeta.img", True)
    if key_bytes(old_h, old_blob) != key_bytes(new_h, new_blob):
        raise ValueError("Root signing key changed")
    if (old_h.rollback_index, old_h.rollback_index_location, old_h.flags) != (new_h.rollback_index, new_h.rollback_index_location, new_h.flags):
        raise ValueError("Root rollback or flags changed")
    def others(ds):
        return Counter(d.encode() for d in ds if getattr(d, "partition_name", None) != "vendor_boot")
    if others(old_ds) != others(new_ds):
        raise ValueError("Unrelated root descriptor changed")
    new_desc = descriptor(new_boot_ds, "vendor_boot")
    if new_desc.encode() != descriptor(new_ds, "vendor_boot").encode():
        raise ValueError("Root does not match new vendor_boot")
    if Counter(d.encode() for d in boot_ds if isinstance(d, avb.AvbPropertyDescriptor)) != Counter(
            d.encode() for d in new_boot_ds if isinstance(d, avb.AvbPropertyDescriptor)):
        raise ValueError("Boot properties changed")
    verify_boot_hash(image, new_desc)
    rebuilt = read(image, new_footer.original_image_size)
    if (decompress(rebuilt.ramdisk) != updated or rebuilt.dtb != boot.dtb
            or rebuilt.bootconfig != boot.bootconfig
            or rebuilt.rebuild(boot.ramdisk) != boot.rebuild(boot.ramdisk)):
        raise ValueError("Unexpected boot payload change")
    report = {"status": "PASS_OFFLINE_PREPARATION",
              "test_sha256": {f.name: sha(f) for f in sorted(test.iterdir())},
              "recovery_sha256": {f.name: sha(f) for f in sorted(recovery.iterdir())},
              "candidate_sha256": record["candidate_signed_sha256"],
              "checks": {"single_ramdisk_target": True, "lz4_roundtrip": True,
                         "dtb_bootconfig_unchanged": True, "boot_footer_properties_unchanged": True,
                         "boot_hash_verified": True, "root_signature_verified": True,
                         "same_root_key_and_rollback": True, "unrelated_descriptors_unchanged": True},
              "device_writes": False, "physical_test": False}
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    raw.unlink()
    desc_image.unlink()
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
