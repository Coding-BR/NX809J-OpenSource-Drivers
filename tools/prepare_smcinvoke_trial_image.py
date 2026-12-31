#!/usr/bin/env python3
"""Prepare and verify a local SMCInvoke trial image pair. Never accesses a device."""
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

from compare_erofs_metadata import metadata
from sign_sensor_candidate import split_signature

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*args, env=None):
    subprocess.run([str(arg) for arg in args], check=True, env=env)


def file_hashes(root):
    return {str(p.relative_to(root)): sha(p) for p in root.rglob("*") if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("previous-vendor", "previous-vbmeta", "candidate", "avb-key",
                 "avbtool", "erofs-bin", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-vendor-sha256", required=True)
    parser.add_argument("--expected-vbmeta-sha256", required=True)
    parser.add_argument("--candidate-record", type=Path,
                        default=ROOT / "validation/smcinvoke-signed-trial.json")
    parser.add_argument("--certificate", type=Path,
                        default=ROOT / "certificates/coding-br-smcinvoke-trial.pem")
    parser.add_argument("--baseline-record", type=Path,
                        help="Verified device result for the currently installed pair")
    parser.add_argument("--pcluster-size", type=int, choices=(8192, 16384, 32768, 65536, 131072, 262144, 524288, 1048576), default=262144)
    args = parser.parse_args()
    record = json.loads(args.candidate_record.read_text())
    if not args.baseline_record:
        raise SystemExit("Verified device baseline required")
    live = json.loads(args.baseline_record.read_text())
    if live.get("status") == "PASS_BOOT_IDENTITY_AND_REGISTRATION":
        values = live["values"]
        if values.get("slot") != "_a" or values.get("boot") != "1":
            raise SystemExit("Verified slot A device baseline required")
        baseline = {"vendor_dlkm.img": values["vendor"], "vbmeta.img": values["vbmeta"]}
        baseline_modules = {"slim-qcom-ngd-ctrl.ko": values["module"]}
    elif live.get("status") == "PASS_IDENTITY_AND_REGISTRATION":
        values = live["properties"]
        if values.get("slot") != "_a" or values.get("boot") != "1" or not all(live["checks"].values()):
            raise SystemExit("Verified slot A device baseline required")
        baseline = {"vendor_dlkm.img": live["hashes"]["vendor_dlkm_a"],
                    "vbmeta.img": live["hashes"]["vbmeta_a"]}
        baseline_modules = {"sps_drv.ko": live["hashes"]["module"]}
    else:
        raise SystemExit("Verified slot A device baseline required")
    expected_module = record["stock_sha256"]
    if args.expected_vendor_sha256 != baseline["vendor_dlkm.img"] or \
       args.expected_vbmeta_sha256 != baseline["vbmeta.img"]:
        raise SystemExit("Expected hashes must match the recorded active baseline")
    if sha(args.previous_vendor) != args.expected_vendor_sha256 or \
       sha(args.previous_vbmeta) != args.expected_vbmeta_sha256:
        raise SystemExit("Baseline image hash mismatch")
    if sha(args.candidate) != record["candidate_signed_sha256"]:
        raise SystemExit("Signed candidate hash mismatch")
    payload, signature = split_signature(args.candidate.read_bytes())
    if hashlib.sha256(payload).hexdigest() != record["candidate_payload_sha256"]:
        raise SystemExit("Candidate payload hash mismatch")
    if not signature:
        raise SystemExit("Candidate lacks a module signature")
    cert = args.certificate
    if "certificate_pem_sha256" in record and sha(cert) != record["certificate_pem_sha256"]:
        raise SystemExit("Candidate certificate hash mismatch")
    args.output.mkdir(parents=True, exist_ok=False)
    out = args.output.resolve()
    (out / "payload").write_bytes(payload)
    (out / "signature.der").write_bytes(signature)
    run("openssl", "cms", "-verify", "-binary", "-inform", "DER",
        "-in", out / "signature.der", "-content", out / "payload",
        "-certfile", cert, "-nointern", "-CAfile", cert, "-purpose", "any",
        "-out", "/dev/null")
    (out / "payload").unlink()
    (out / "signature.der").unlink()

    # Read the hashtree parameters from the supplied baseline.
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
        raise SystemExit("Unsupported baseline hashtree parameters")

    erofs = args.erofs_bin.resolve()
    info = subprocess.check_output([str(erofs / "dump.erofs"), "-s",
                                    str(args.previous_vendor)], text=True)
    uuid = re.search(r"Filesystem UUID:\s*([0-9a-fA-F-]{36})", info)
    if not uuid:
        raise SystemExit("Cannot identify baseline EROFS UUID")
    source = out / "tree"
    run(erofs / "fsck.erofs", "--extract=" + str(source), args.previous_vendor)
    original = file_hashes(source)
    paths = ["/"] + ["/" + str(p.relative_to(source)) for p in source.rglob("*")]
    attrs = metadata(args.previous_vendor, erofs / "dump.erofs", paths)
    contexts = []
    for path, (_, uid, gid, values) in sorted(attrs.items()):
        labels = [v[len(b"selinux"):].decode() for i, v in values
                  if i == 6 and v.startswith(b"selinux")]
        if uid or gid or len(values) != 1 or len(labels) != 1:
            raise SystemExit("Unsupported ownership or xattrs for " + path)
        full = "/vendor_dlkm" + ("" if path == "/" else path)
        contexts.append(re.escape(full) + " " + labels[0])
    context_file = out / "file_contexts"
    context_file.write_text("\n".join(contexts) + "\n")
    target = source / "lib/modules/smcinvoke_dlkm.ko"
    for name, expected_hash in baseline_modules.items():
        if sha(source / "lib/modules" / name) != expected_hash:
            raise SystemExit("Baseline module identity mismatch: " + name)
    if sha(target) != expected_module:
        raise SystemExit("Baseline does not contain the expected module")
    target_stat = target.stat()
    shutil.copyfile(args.candidate, target)
    os.utime(target, ns=(target_stat.st_atime_ns, target_stat.st_mtime_ns))

    test, recovery = out / "test", out / "recovery"
    test.mkdir()
    recovery.mkdir()
    shutil.copyfile(args.previous_vendor, recovery / "vendor_dlkm.img")
    shutil.copyfile(args.previous_vbmeta, recovery / "vbmeta.img")
    vendor = test / "vendor_dlkm.img"
    mkfs_env = os.environ.copy()
    if mkfs_env.get("NX809J_MKFS_PRELOAD"):
        mkfs_env["LD_PRELOAD"] = mkfs_env["NX809J_MKFS_PRELOAD"]
    run(erofs / "mkfs.erofs", "--quiet", "-Efragments,ztailpacking", "--all-root", "--preserve-mtime", "-T", "1230768000",
        "-z", "lz4hc,12", "-C", str(args.pcluster_size),
        "-U", uuid.group(1),
        "--mount-point=/vendor_dlkm", "--file-contexts=" + str(context_file),
        vendor, source, env=mkfs_env)
    run(sys.executable, args.avbtool, "add_hashtree_footer", "--image", vendor,
        "--partition_size", args.previous_vendor.stat().st_size, "--partition_name",
        "vendor_dlkm", "--hash_algorithm", tree.hash_algorithm, "--salt",
        tree.salt.hex(), "--do_not_generate_fec")
    run(sys.executable, args.avbtool, "make_vbmeta_image", "--output",
        test / "vbmeta.img", "--padding_size", args.previous_vbmeta.stat().st_size,
        "--algorithm", "SHA256_RSA4096", "--key", args.avb_key,
        "--include_descriptors_from_image", recovery / "vbmeta.img",
        "--include_descriptors_from_image", vendor)
    run(sys.executable, ROOT / "tools/compare_erofs_metadata.py", "--previous",
        recovery / "vendor_dlkm.img", "--test", vendor, "--tree", source,
        "--dump", erofs / "dump.erofs")
    run(sys.executable, ROOT / "tools/verify_imem_avb.py", "--avbtool", args.avbtool,
        "--previous-vbmeta", recovery / "vbmeta.img", "--test-vbmeta",
        test / "vbmeta.img", "--test-vendor", vendor)
    check = out / "check"
    run(erofs / "fsck.erofs", "--extract=" + str(check), vendor)
    actual = file_hashes(check)
    expected = dict(original)
    expected["lib/modules/smcinvoke_dlkm.ko"] = sha(args.candidate)
    if actual != expected:
        raise SystemExit("Extracted file contents differ from expected")
    print("PASS local images verified")
    for path in (test / "vendor_dlkm.img", test / "vbmeta.img",
                 recovery / "vendor_dlkm.img", recovery / "vbmeta.img"):
        print(sha(path), path)


if __name__ == "__main__":
    main()
