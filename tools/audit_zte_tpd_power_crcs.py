#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the touchscreen candidate's three additional power imports from source."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-zte-tpd"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "build", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    source = json.loads((REF / "device-power-source-20270101.json").read_text())
    plan = json.loads((REF / "device-kernel-crc-plan-20270101.json").read_text())
    expected = json.loads((REF / "power-imports.json").read_text())["imports"]
    if (sha(a.kernel / source["kernel_path"]) != source["sha256"]
            or sha(a.build / ".config") != plan["kernel_config_sha256"]):
        raise SystemExit("Unexpected source or configuration")
    target = Path(source["target"])
    obj = a.build / target
    cmd = obj.parent / ("." + obj.name + ".cmd")
    generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-fA-F]+)$", cmd.read_text(), re.M))
    output = subprocess.check_output(["modprobe", "--show-modversions", str(a.candidate)], text=True)
    imports = {n: c for c, n in (line.split() for line in output.splitlines())}
    if sha(a.candidate) != "602a4022db7c071427f330ef03fd81c8d13b67184b28e91fb2d57efc86c542a9":
        raise SystemExit("Unexpected diagnostic candidate")
    checks = {}
    for name, record in expected.items():
        if generated.get(name) != record["crc"] or imports.get(name) != record["crc"]:
            raise SystemExit("Power source CRC mismatch: " + name)
        checks[name] = record["crc"]
    result = {"candidate_sha256": sha(a.candidate), "config_sha256": sha(a.build / ".config"),
              "source_sha256": source["sha256"], "source_record": "references/nx809j-zte-tpd/device-power-source-20270101.json",
              "object_sha256": sha(obj), "generated_crcs": checks, "hardware_tested": False}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(f"Matched {len(checks)} additional power CRCs")


if __name__ == "__main__":
    main()
