#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prepare a local SMCInvoke vendor_boot, vendor_dlkm and vbmeta trial.

This tool never accesses a device. It supports only the verified NX809J v4
single-ramdisk layout. A separate authorization is required for any write.
"""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

from vendor_boot_ramdisk import read, decompress, compress, unique, replace

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_avb(path):
    spec = importlib.util.spec_from_file_location("avbtool", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def parse(avb, path, signed=False):
    image = avb.ImageHandler(str(path), read_only=True)
    footer, header, descriptors, _ = avb.Avb()._parse_image(image)
    image.seek(footer.vbmeta_offset if footer else 0)
    blob = image.read(header.SIZE + header.authentication_data_block_size
                      + header.auxiliary_data_block_size)
    if signed and (not header.algorithm_type or header.flags
                   or not avb.verify_vbmeta_signature(header, blob)):
        raise ValueError("Invalid signed vbmeta")
    return footer, header, descriptors, blob


def descriptor(ds, name):
    found = [d for d in ds if getattr(d, "partition_name", None) == name]
    if len(found) != 1:
        raise ValueError("Expected one descriptor for " + name)
    return found[0]


def key_bytes(h, blob):
    start = h.SIZE + h.authentication_data_block_size + h.public_key_offset
    return blob[start:start + h.public_key_size]


def verify_boot_hash(path, desc):
    h = hashlib.new(desc.hash_algorithm)
    h.update(desc.salt)
    with open(path, "rb") as f:
        remaining = desc.image_size
        while remaining:
            block = f.read(min(remaining, 1024 * 1024))
            if not block:
                raise ValueError("Truncated boot image")
            h.update(block)
            remaining -= len(block)
    if h.digest() != desc.digest:
        raise ValueError("Boot hash does not match descriptor")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("vendor-boot", "baseline-vendor", "baseline-vbmeta",
                 "trial-vendor", "trial-vbmeta", "candidate", "avbtool",
                 "avb-key", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    pre = json.loads((ROOT / "validation/smcinvoke-image-preflight.json").read_text())
    result = json.loads((ROOT / "validation/smcinvoke-device-result.json").read_text())
    signed = json.loads((ROOT / "validation/smcinvoke-signed-trial.json").read_text())
    expected = ((a.vendor_boot, result["vendor_boot"]["sha256"]),
                (a.baseline_vendor, pre["baseline"]["vendor_dlkm_a"]),
                (a.baseline_vbmeta, pre["baseline"]["vbmeta_a"]),
                (a.trial_vendor, pre["trial"]["vendor_dlkm_a"]),
                (a.trial_vbmeta, pre["trial"]["vbmeta_a"]),
                (a.candidate, signed["candidate_signed_sha256"]))
    if any(sha(path) != digest for path, digest in expected):
        raise ValueError("An input hash differs from the verified record")
    if a.output.exists():
        raise ValueError("Output must be a new directory")
    avb = load_avb(a.avbtool)
    footer, _, boot_ds, _ = parse(avb, a.vendor_boot)
    _, old_h, old_ds, old_blob = parse(avb, a.baseline_vbmeta, True)
    _, trial_h, trial_ds, trial_blob = parse(avb, a.trial_vbmeta, True)
    boot_desc = descriptor(boot_ds, "vendor_boot")
    if not isinstance(boot_desc, avb.AvbHashDescriptor) or boot_desc.flags:
        raise ValueError("Unsupported vendor_boot descriptor")
    if boot_desc.encode() != descriptor(old_ds, "vendor_boot").encode():
        raise ValueError("Baseline boot descriptor mismatch")
    if boot_desc.encode() != descriptor(trial_ds, "vendor_boot").encode():
        raise ValueError("Trial unexpectedly changes vendor_boot")
    verify_boot_hash(a.vendor_boot, boot_desc)
    if key_bytes(old_h, old_blob) != key_bytes(trial_h, trial_blob):
        raise ValueError("Trial key differs from baseline")
    if not footer or footer.original_image_size != boot_desc.image_size:
        raise ValueError("Unexpected boot footer")
    boot = read(a.vendor_boot, footer.original_image_size)
    archive = decompress(boot.ramdisk)
    name = "lib/modules/smcinvoke_dlkm.ko"
    entry = unique(archive, name)
    if hashlib.sha256(archive[entry.start:entry.end]).hexdigest() != signed["stock_sha256"]:
        raise ValueError("Unexpected stock ramdisk module")
    updated = replace(archive, name, a.candidate.read_bytes())
    new_ramdisk = compress(updated)
    payload = boot.rebuild(new_ramdisk)
    out = a.output.resolve()
    out.mkdir(parents=True)
    test, recovery = out / "test", out / "recovery"
    test.mkdir()
    recovery.mkdir()
    for src, name in ((a.vendor_boot, "vendor_boot.img"),
                      (a.baseline_vendor, "vendor_dlkm.img"),
                      (a.baseline_vbmeta, "vbmeta.img")):
        shutil.copyfile(src, recovery / name)
    shutil.copyfile(a.trial_vendor, test / "vendor_dlkm.img")
    raw = out / "boot-payload.tmp"
    raw.write_bytes(payload)
    desc_image = out / "boot-descriptor.vbmeta"
    tool = [sys.executable, str(a.avbtool)]
    common = ["--partition_size", str(a.vendor_boot.stat().st_size),
              "--partition_name", "vendor_boot", "--hash_algorithm", boot_desc.hash_algorithm,
              "--salt", boot_desc.salt.hex()]
    subprocess.run(tool + ["add_hash_footer", "--image", str(raw)] + common
                   + ["--do_not_append_vbmeta_image", "--output_vbmeta_image", str(desc_image)],
                   check=True)
    image = test / "vendor_boot.img"
    shutil.copyfile(raw, image)
    prop_args = []
    for d in boot_ds:
        if isinstance(d, avb.AvbPropertyDescriptor):
            prop_args += ["--prop", d.key + ":" + d.value.decode("utf-8")]
        elif not isinstance(d, avb.AvbHashDescriptor):
            raise ValueError("Unsupported boot footer descriptor")
    subprocess.run(tool + ["add_hash_footer", "--image", str(image)] + common + prop_args,
                   check=True)
    subprocess.run(tool + ["make_vbmeta_image", "--output", str(test / "vbmeta.img"),
                   "--padding_size", str(a.baseline_vbmeta.stat().st_size),
                   "--algorithm", "SHA256_RSA4096", "--key", str(a.avb_key),
                   "--include_descriptors_from_image", str(a.baseline_vbmeta),
                   "--include_descriptors_from_image", str(test / "vendor_dlkm.img"),
                   "--include_descriptors_from_image", str(desc_image)], check=True)
    new_footer, _, new_boot_ds, _ = parse(avb, image)
    _, new_h, new_ds, new_blob = parse(avb, test / "vbmeta.img", True)
    if key_bytes(old_h, old_blob) != key_bytes(new_h, new_blob):
        raise ValueError("New vbmeta key differs from baseline")
    if (old_h.rollback_index, old_h.rollback_index_location) != (
            new_h.rollback_index, new_h.rollback_index_location):
        raise ValueError("Rollback settings changed")
    def others(ds):
        return Counter(d.encode() for d in ds
                       if getattr(d, "partition_name", None) not in ("vendor_boot", "vendor_dlkm"))
    if others(old_ds) != others(new_ds):
        raise ValueError("An unrelated vbmeta descriptor changed")
    new_boot_desc = descriptor(new_boot_ds, "vendor_boot")
    if new_boot_desc.encode() != descriptor(new_ds, "vendor_boot").encode():
        raise ValueError("New root does not match vendor_boot")
    _, _, vendor_ds, _ = parse(avb, test / "vendor_dlkm.img")
    if descriptor(vendor_ds, "vendor_dlkm").encode() != descriptor(new_ds, "vendor_dlkm").encode():
        raise ValueError("New root does not match vendor_dlkm")
    old_props = Counter(d.encode() for d in boot_ds if isinstance(d, avb.AvbPropertyDescriptor))
    new_props = Counter(d.encode() for d in new_boot_ds if isinstance(d, avb.AvbPropertyDescriptor))
    if old_props != new_props:
        raise ValueError("Boot footer properties changed")
    verify_boot_hash(image, new_boot_desc)
    rebuilt = read(image, new_footer.original_image_size)
    if (decompress(rebuilt.ramdisk) != updated or rebuilt.dtb != boot.dtb
            or rebuilt.bootconfig != boot.bootconfig
            or rebuilt.rebuild(boot.ramdisk) != boot.rebuild(boot.ramdisk)):
        raise ValueError("Rebuilt boot payload differs from expected")
    report = {
        "status": "PASS_OFFLINE_PREPARATION",
        "test_sha256": {p.name: sha(p) for p in sorted(test.iterdir())},
        "recovery_sha256": {p.name: sha(p) for p in sorted(recovery.iterdir())},
        "candidate_sha256": signed["candidate_signed_sha256"],
        "checks": {"ramdisk_single_target_changed": True, "lz4_roundtrip": True,
                   "dtb_and_bootconfig_unchanged": True, "boot_footer_properties_unchanged": True,
                   "boot_hash_verified": True, "root_signature_verified": True,
                   "same_root_key_and_rollback": True, "unrelated_descriptors_unchanged": True,
                   "root_matches_both_images": True},
        "device_writes": False, "physical_test": False,
        "limits": ["Vendor boot and recovery boot behavior remain untested.",
                   "A separate authorization and verified recovery path are required."]}
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    raw.unlink()
    desc_image.unlink()
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
