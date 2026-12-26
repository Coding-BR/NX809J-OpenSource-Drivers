#!/usr/bin/env python3
"""Compare protected module imports with collected device modules and provider."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    text = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc.lower() for crc, name in
            (line.split() for line in text.splitlines() if line.strip())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", type=Path, required=True)
    parser.add_argument("--consumer", type=Path, required=True)
    parser.add_argument("--observed-modules", type=Path, required=True)
    parser.add_argument("--kernel-crcs", type=Path,
                        help="Verified export report from the device boot image")
    args = parser.parse_args()
    files = sorted(args.observed_modules.glob("*.ko"))
    if not files:
        parser.error("No independently collected modules")
    observed = {}
    for path in files:
        for name, crc in versions(path, "--show-modversions").items():
            observed.setdefault(name, {}).setdefault(crc, []).append(path.name)
    exports = versions(args.provider, "--show-exports")
    kernel = json.loads(args.kernel_crcs.read_text())["selected"] if args.kernel_crcs else {}
    results = {}
    for label, path in (("provider", args.provider), ("consumer", args.consumer)):
        imports = versions(path, "--show-modversions")
        matched, local, kernel_matches, unknown, conflicts = {}, {}, {}, {}, {}
        for name, crc in sorted(imports.items()):
            if label == "consumer" and name in exports:
                local[name] = {"requested": crc, "provider": exports[name],
                               "match": crc == exports[name]}
            elif name in kernel and kernel[name]["crc"].lower() != crc:
                conflicts[name] = {"requested": crc, "kernel": kernel[name]["crc"]}
            elif name in observed and set(observed[name]) != {crc}:
                conflicts[name] = {"requested": crc, "observed": observed[name]}
            elif name in kernel:
                kernel_matches[name] = crc
            elif name not in observed:
                unknown[name] = crc
            else:
                matched[name] = crc
        magic = subprocess.check_output(["modinfo", "-F", "vermagic", str(path)],
                                        text=True).strip()
        results[label] = {
            "sha256": digest(path), "vermagic": magic, "import_count": len(imports),
            "observed_matches": matched, "local_provider": local,
            "kernel_image_matches": kernel_matches,
            "unobserved": unknown, "conflicts": conflicts,
        }
    print(json.dumps({"observed_module_count": len(files), "modules": results,
        "limitations": ["Unobserved CRCs require independent verification.",
                        "Matching imports do not establish loader acceptance."]}, indent=2))
    if any(r["conflicts"] or any(not v["match"] for v in r["local_provider"].values())
           for r in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
