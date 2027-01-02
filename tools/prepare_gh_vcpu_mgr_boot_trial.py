#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Stage a gh-vcpu-mgr vendor_boot trial offline. No device access or flashing."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from audit_offline_candidate import verify_signature
from prepare_smcinvoke_boot_trial import sha, load_avb, parse, descriptor, key_bytes, verify_boot_hash
from vendor_boot_ramdisk import read, decompress, compress, unique, replace

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("vendor-boot", "baseline-vbmeta", "candidate", "certificate", "avbtool", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--avb-key", type=Path, help="Existing key matching the baseline root, if available")
    a = p.parse_args()
    live = json.loads((ROOT / "validation/gh-mem-notifier-device-result-20270102.json").read_text())
    signed = json.loads((ROOT / "validation/gh-vcpu-mgr-signed-trial-20270102.json").read_text())
    source = json.loads((ROOT / "validation/gh-vcpu-mgr-reproducibility-20270102.json").read_text())
    for path, expected in ((a.vendor_boot, live["probe"]["values"]["vendor_boot"]),
                           (a.baseline_vbmeta, live["probe"]["values"]["vbmeta"]),
                           (a.candidate, signed["signed_sha256"]),
                           (a.certificate, signed["certificate_sha256"])):
        if sha(path) != expected:
            raise ValueError("Input differs from the verified record: " + path.name)
    verify_signature(a.candidate, a.certificate)
    if a.output.exists():
        raise ValueError("Output must be a new directory")
    avb = load_avb(a.avbtool)
    footer, _, boot_ds, _ = parse(avb, a.vendor_boot)
    _, old_h, old_ds, old_blob = parse(avb, a.baseline_vbmeta, True)
    boot_desc = descriptor(boot_ds, "vendor_boot")
    if (not footer or not isinstance(boot_desc, avb.AvbHashDescriptor) or boot_desc.flags
            or footer.original_image_size != boot_desc.image_size
            or boot_desc.encode() != descriptor(old_ds, "vendor_boot").encode()):
        raise ValueError("Unsupported or inconsistent baseline boot descriptor")
    verify_boot_hash(a.vendor_boot, boot_desc)
    if a.avb_key:
        with tempfile.TemporaryDirectory() as tmp:
            pub = Path(tmp) / "key.avbpubkey"
            subprocess.run([sys.executable, str(a.avbtool), "extract_public_key",
                            "--key", str(a.avb_key), "--output", str(pub)], check=True)
            if pub.read_bytes() != key_bytes(old_h, old_blob):
                raise ValueError("AVB key does not match the baseline root")
    boot = read(a.vendor_boot, footer.original_image_size)
    archive = decompress(boot.ramdisk)
    # Preserve the previously validated mem_buf in the current baseline.
    previous = unique(archive, "lib/modules/mem_buf.ko")
    previous_record = json.loads((ROOT / "validation/mem-buf-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous.start:previous.end]).hexdigest() != previous_record["signed_sha256"]:
        raise ValueError("Unexpected prior mem_buf in baseline")
    previous_msgq = unique(archive, "lib/modules/mem_buf_msgq.ko")
    previous_msgq_record = json.loads((ROOT / "validation/mem-buf-msgq-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous_msgq.start:previous_msgq.end]).hexdigest() != previous_msgq_record["signed_sha256"]:
        raise ValueError("Unexpected prior mem_buf_msgq in baseline")
    previous_dev = unique(archive, "lib/modules/mem_buf_dev.ko")
    previous_dev_record = json.loads((ROOT / "validation/mem-buf-dev-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous_dev.start:previous_dev.end]).hexdigest() != previous_dev_record["signed_sha256"]:
        raise ValueError("Unexpected prior mem_buf_dev in baseline")
    previous_gh = unique(archive, "lib/modules/gh_msgq.ko")
    previous_gh_record = json.loads((ROOT / "validation/gh-msgq-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous_gh.start:previous_gh.end]).hexdigest() != previous_gh_record["signed_sha256"]:
        raise ValueError("Unexpected prior gh_msgq in baseline")
    previous_arm = unique(archive, "lib/modules/gh_arm_drv.ko")
    previous_arm_record = json.loads((ROOT / "validation/gh-arm-drv-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous_arm.start:previous_arm.end]).hexdigest() != previous_arm_record["signed_sha256"]:
        raise ValueError("Unexpected prior gh_arm_drv in baseline")
    previous_dbl = unique(archive, "lib/modules/gh_dbl.ko")
    previous_dbl_record = json.loads((ROOT / "validation/gh-dbl-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous_dbl.start:previous_dbl.end]).hexdigest() != previous_dbl_record["signed_sha256"]:
        raise ValueError("Unexpected prior gh_dbl in baseline")
    previous_rm = unique(archive, "lib/modules/gh_rm_drv.ko")
    previous_rm_record = json.loads((ROOT / "validation/gh-rm-drv-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous_rm.start:previous_rm.end]).hexdigest() != previous_rm_record["signed_sha256"]:
        raise ValueError("Unexpected prior gh_rm_drv in baseline")
    previous_tz = unique(archive, "lib/modules/qcom_tzmem.ko")
    previous_tz_record = json.loads((ROOT / "validation/qcom-tzmem-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous_tz.start:previous_tz.end]).hexdigest() != previous_tz_record["signed_sha256"]:
        raise ValueError("Unexpected prior qcom_tzmem in baseline")
    previous_scm = unique(archive, "lib/modules/qcom-scm.ko")
    previous_scm_record = json.loads((ROOT / "validation/qcom-scm-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous_scm.start:previous_scm.end]).hexdigest() != previous_scm_record["signed_sha256"]:
        raise ValueError("Unexpected prior qcom-scm in baseline")
    previous_mp = unique(archive, "lib/modules/mem-prot.ko")
    previous_mp_record = json.loads((ROOT / "validation/mem-prot-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous_mp.start:previous_mp.end]).hexdigest() != previous_mp_record["signed_sha256"]:
        raise ValueError("Unexpected prior mem-prot in baseline")
    previous_heap = unique(archive, "lib/modules/gh_rm_heap_manager.ko")
    previous_heap_record = json.loads((ROOT / "validation/gh-rm-heap-manager-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous_heap.start:previous_heap.end]).hexdigest() != previous_heap_record["signed_sha256"]:
        raise ValueError("Unexpected prior gh_rm_heap_manager in baseline")
    previous_notifier = unique(archive, "lib/modules/gh_mem_notifier.ko")
    previous_notifier_record = json.loads((ROOT / "validation/gh-mem-notifier-signed-trial-20270102.json").read_text())
    if hashlib.sha256(archive[previous_notifier.start:previous_notifier.end]).hexdigest() != previous_notifier_record["signed_sha256"]:
        raise ValueError("Unexpected prior gh_mem_notifier in baseline")
    name = "lib/modules/gh_vcpu_mgr.ko"
    entry = unique(archive, name)
    original = archive[entry.start:entry.end]
    if hashlib.sha256(original).hexdigest() != source["stock_sha256"]:
        raise ValueError("Unexpected original gh-vcpu-mgr")
    updated = replace(archive, name, a.candidate.read_bytes())
    payload = boot.rebuild(compress(updated))
    out = a.output.resolve()
    out.mkdir(parents=True)
    stage = out / ("test" if a.avb_key else "staged-not-for-flashing")
    stage.mkdir()
    raw = out / "boot-payload.tmp"
    raw.write_bytes(payload)
    desc_image = out / "vendor_boot-descriptor.vbmeta"
    tool = [sys.executable, str(a.avbtool)]
    common = ["--partition_size", str(a.vendor_boot.stat().st_size), "--partition_name", "vendor_boot",
              "--hash_algorithm", boot_desc.hash_algorithm, "--salt", boot_desc.salt.hex()]
    subprocess.run(tool + ["add_hash_footer", "--image", str(raw)] + common
                   + ["--do_not_append_vbmeta_image", "--output_vbmeta_image", str(desc_image)], check=True)
    image = stage / "vendor_boot.img"
    shutil.copyfile(raw, image)
    props = []
    for d in boot_ds:
        if isinstance(d, avb.AvbPropertyDescriptor):
            props += ["--prop", d.key + ":" + d.value.decode("utf-8")]
        elif not isinstance(d, avb.AvbHashDescriptor):
            raise ValueError("Unsupported boot footer descriptor")
    subprocess.run(tool + ["add_hash_footer", "--image", str(image)] + common + props, check=True)
    new_footer, _, new_boot_ds, _ = parse(avb, image)
    new_desc = descriptor(new_boot_ds, "vendor_boot")
    verify_boot_hash(image, new_desc)
    rebuilt = read(image, new_footer.original_image_size)
    if (decompress(rebuilt.ramdisk) != updated or rebuilt.dtb != boot.dtb
            or rebuilt.bootconfig != boot.bootconfig
            or rebuilt.rebuild(boot.ramdisk) != boot.rebuild(boot.ramdisk)
            or new_desc.encode() != descriptor(parse(avb, desc_image)[2], "vendor_boot").encode()
            or Counter(d.encode() for d in boot_ds if isinstance(d, avb.AvbPropertyDescriptor))
            != Counter(d.encode() for d in new_boot_ds if isinstance(d, avb.AvbPropertyDescriptor))):
        raise ValueError("Unexpected boot payload or descriptor change")
    if a.avb_key:
        subprocess.run(tool + ["make_vbmeta_image", "--output", str(stage / "vbmeta.img"),
                                "--padding_size", str(a.baseline_vbmeta.stat().st_size),
                                "--algorithm", "SHA256_RSA4096", "--key", str(a.avb_key),
                                "--include_descriptors_from_image", str(a.baseline_vbmeta),
                                "--include_descriptors_from_image", str(desc_image)], check=True)
        _, h, ds, blob = parse(avb, stage / "vbmeta.img", True)
        def others(items):
            return Counter(d.encode() for d in items if getattr(d, "partition_name", None) != "vendor_boot")
        if (key_bytes(h, blob) != key_bytes(old_h, old_blob)
                or (h.rollback_index, h.rollback_index_location, h.flags)
                != (old_h.rollback_index, old_h.rollback_index_location, old_h.flags)
                or others(old_ds) != others(ds) or descriptor(ds, "vendor_boot").encode() != new_desc.encode()):
            raise ValueError("Root key, rollback or unrelated descriptors changed")
    result = {"status": "PASS_OFFLINE_PAIR" if a.avb_key else "PARTIAL_NEEDS_MATCHING_AVB_KEY",
              "candidate_signed_sha256": signed["signed_sha256"],
              "vendor_boot_sha256": sha(image), "descriptor_sha256": sha(desc_image),
              "test_pair_ready": bool(a.avb_key), "single_ramdisk_target_verified": True,
              "boot_hash_verified": True, "root_signature_verified": bool(a.avb_key),
              "device_writes": False, "physical_test": False}
    if a.avb_key:
        result["vbmeta_sha256"] = sha(stage / "vbmeta.img")
    (out / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    raw.unlink()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
