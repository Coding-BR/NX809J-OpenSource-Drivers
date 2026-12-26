#!/usr/bin/env python3
"""Prepare a local test image pair for protected modules. Never accesses a device."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from compare_erofs_metadata import metadata
from sign_sensor_candidate import split_signature

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("zte_misc", "zte_charger_policy")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*args):
    subprocess.run([str(arg) for arg in args], check=True)


def file_hashes(root):
    return {str(p.relative_to(root)): sha(p) for p in root.rglob("*") if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("previous-vendor", "previous-vbmeta", "candidate-dir", "avb-key",
                 "avbtool", "erofs-bin", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    baseline = json.loads((ROOT / "validation/zte-misc-device-preflight.json").read_text())
    signed = json.loads((ROOT / "validation/zte-misc-protected-signature.json").read_text())
    cert = ROOT / signed["certificate"]
    if sha(cert) != signed["certificate_sha256"]:
        raise SystemExit("Certificate hash mismatch")
    for path, partition in ((args.previous_vendor, "vendor_dlkm_a"),
                            (args.previous_vbmeta, "vbmeta_a")):
        if sha(path) != baseline["partition_sha256"][partition]:
            raise SystemExit(f"Baseline hash mismatch: {partition}")
    candidates = {}
    for name in MODULES:
        path = args.candidate_dir / (name + ".ko")
        record = signed["modules"][name]
        if sha(path) != record["signed_sha256"]:
            raise SystemExit(f"Signed hash mismatch: {name}")
        payload, signature = split_signature(path.read_bytes())
        if not signature or hashlib.sha256(payload).hexdigest() != record["payload_sha256"]:
            raise SystemExit(f"Payload mismatch: {name}")
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "payload").write_bytes(payload)
            (tmp / "signature.der").write_bytes(signature)
            run("openssl", "cms", "-verify", "-binary", "-inform", "DER",
                "-in", tmp / "signature.der", "-content", tmp / "payload",
                "-certfile", cert, "-nointern", "-CAfile", cert, "-purpose", "any",
                "-out", "/dev/null")
        candidates[name] = path

    spec = importlib.util.spec_from_file_location("avbtool", args.avbtool)
    avb = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = avb
    spec.loader.exec_module(avb)
    image = avb.ImageHandler(str(args.previous_vendor), read_only=True)
    _, _, descriptors, _ = avb.Avb()._parse_image(image)
    trees = [d for d in descriptors if isinstance(d, avb.AvbHashtreeDescriptor)
             and d.partition_name == "vendor_dlkm"]
    if len(trees) != 1:
        raise SystemExit("Expected one vendor_dlkm hashtree")
    tree = trees[0]
    if (tree.data_block_size != 4096 or tree.hash_block_size != 4096 or
            tree.hash_algorithm != "sha256" or tree.fec_num_roots or tree.flags):
        raise SystemExit("Unsupported hashtree parameters")
    args.output.mkdir(parents=True, exist_ok=False)
    out = args.output.resolve()
    erofs = args.erofs_bin.resolve()
    info = subprocess.check_output([str(erofs / "dump.erofs"), "-s",
                                    str(args.previous_vendor)], text=True)
    uuid = re.search(r"Filesystem UUID:\s*([0-9a-fA-F-]{36})", info)
    if not uuid:
        raise SystemExit("Missing EROFS UUID")
    source = out / "tree"
    run(erofs / "fsck.erofs", "--extract=" + str(source), args.previous_vendor)
    expected = file_hashes(source)
    paths = ["/"] + ["/" + str(p.relative_to(source)) for p in source.rglob("*")]
    attrs = metadata(args.previous_vendor, erofs / "dump.erofs", paths)
    contexts = []
    for path, (_, uid, gid, values) in sorted(attrs.items()):
        labels = [v[len(b"selinux"):].decode() for i, v in values
                  if i == 6 and v.startswith(b"selinux")]
        if uid or gid or len(values) != 1 or len(labels) != 1:
            raise SystemExit("Unsupported ownership or xattrs: " + path)
        contexts.append(re.escape("/vendor_dlkm" + ("" if path == "/" else path))
                        + " " + labels[0])
    context_file = out / "file_contexts"
    context_file.write_text("\n".join(contexts) + "\n")
    for name, candidate in candidates.items():
        relative = "lib/modules/" + name + ".ko"
        target = source / relative
        if sha(target) != baseline["stock_module_sha256"][name]:
            raise SystemExit(f"Original module mismatch: {name}")
        original_stat = target.stat()
        shutil.copyfile(candidate, target)
        os.utime(target, ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns))
        expected[relative] = sha(candidate)
    test, recovery = out / "test", out / "recovery"
    test.mkdir()
    recovery.mkdir()
    shutil.copyfile(args.previous_vendor, recovery / "vendor_dlkm.img")
    shutil.copyfile(args.previous_vbmeta, recovery / "vbmeta.img")
    vendor = test / "vendor_dlkm.img"
    run(erofs / "mkfs.erofs", "--quiet", "--all-root", "--preserve-mtime", "-T", "1230768000",
        "-z", "lz4hc,12", "-C", "8192", "-U", uuid.group(1),
        "--mount-point=/vendor_dlkm", "--file-contexts=" + str(context_file), vendor, source)
    run(sys.executable, args.avbtool, "add_hashtree_footer", "--image", vendor,
        "--partition_size", args.previous_vendor.stat().st_size, "--partition_name", "vendor_dlkm",
        "--hash_algorithm", tree.hash_algorithm, "--salt", tree.salt.hex(), "--do_not_generate_fec")
    run(sys.executable, args.avbtool, "make_vbmeta_image", "--output", test / "vbmeta.img",
        "--padding_size", args.previous_vbmeta.stat().st_size, "--algorithm", "SHA256_RSA4096",
        "--key", args.avb_key, "--include_descriptors_from_image", recovery / "vbmeta.img",
        "--include_descriptors_from_image", vendor)
    run(sys.executable, ROOT / "tools/compare_erofs_metadata.py", "--previous", recovery / "vendor_dlkm.img",
        "--test", vendor, "--tree", source, "--dump", erofs / "dump.erofs")
    run(sys.executable, ROOT / "tools/verify_imem_avb.py", "--avbtool", args.avbtool,
        "--previous-vbmeta", recovery / "vbmeta.img", "--test-vbmeta", test / "vbmeta.img",
        "--test-vendor", vendor)
    check = out / "check"
    run(erofs / "fsck.erofs", "--extract=" + str(check), vendor)
    if file_hashes(check) != expected:
        raise SystemExit("Extracted file contents differ")
    print("PASS local images verified")
    for path in (test / "vendor_dlkm.img", test / "vbmeta.img", recovery / "vendor_dlkm.img", recovery / "vbmeta.img"):
        print(sha(path), path)


if __name__ == "__main__":
    main()
