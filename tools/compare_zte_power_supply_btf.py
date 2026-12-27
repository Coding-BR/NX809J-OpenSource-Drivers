#!/usr/bin/env python3
"""Compare named record layouts and enum values against an archived NX809J BTF."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

# Private types are absent from the archived vmlinux BTF. Do not count them as matches.
PRIVATE = {
    "STRUCT zte_power_supply", "STRUCT zte_power_supply_desc",
    "ENUM zte_power_supply_property", "STRUCT zte_devres",
    "STRUCT zte_match_device_node_array_param",
}
REQUIRED = {
    "STRUCT device", "STRUCT thermal_cooling_device", "STRUCT thermal_cooling_device_ops",
    "STRUCT power_supply_config", "STRUCT work_struct", "STRUCT delayed_work",
    "STRUCT device_node", "STRUCT led_trigger", "STRUCT power_supply_battery_info",
    "UNION power_supply_propval", "ENUM power_supply_type",
    "ENUM power_supply_property", "ENUM power_supply_usb_type",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def select_types(records):
    result = defaultdict(set)
    for item in records:
        kind, name = item["kind"], item.get("name")
        if kind not in ("STRUCT", "UNION", "ENUM", "ENUM64") or name in (None, "", "(anon)"):
            continue
        if kind.startswith("ENUM"):
            fields = tuple((field["name"], field["val"]) for field in item["values"])
        else:
            fields = tuple((field["name"], field["bits_offset"], field.get("bitfield_size", 0))
                           for field in item["members"])
        result[f"{kind} {name}"].add((item["size"], fields))
    return result


def read_types(path):
    content = subprocess.check_output(["bpftool", "btf", "dump", "file", path, "format", "raw", "-j"])
    return select_types(json.loads(content)["types"])


def compare(candidate, device):
    shared = candidate.keys() & device.keys()
    mismatches = sorted(k for k in shared if not candidate[k] <= device[k])
    absent = sorted(candidate.keys() - device.keys())
    missing_required = sorted(REQUIRED - shared)
    matched = shared - set(mismatches)
    return {
        "candidate_named_types": len(candidate),
        "shared": len(shared),
        "matched": len(matched),
        "mismatches": mismatches,
        "absent_in_device_vmlinux": absent,
        "missing_required": missing_required,
        "matched_names": sorted(matched),
        "passed_shared_layout_check": not (mismatches or missing_required or set(absent) - PRIVATE),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--object", type=Path, required=True, help="Unstripped local .o")
    parser.add_argument("--device-btf", type=Path, required=True, help="Read-only vmlinux BTF copy")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        local = Path(tmp) / "candidate.btf"
        subprocess.run(["pahole", f"--btf_encode_detached={local}", args.object], check=True)
        report = compare(read_types(local), read_types(args.device_btf))
    report.update(
        device_vmlinux_btf_sha256=digest(args.device_btf.read_bytes()),
        candidate_object_sha256=digest(args.object.read_bytes()),
        pahole=subprocess.check_output(["pahole", "--version"], text=True).strip(),
        bpftool=subprocess.check_output(["bpftool", "version"], text=True).splitlines()[0],
        limitations=[
            "Compares kind, name, size, ordered member names, bit offsets, bitfield widths and enum values.",
            "Each candidate layout must occur among the kernel layouts with the same kind and name.",
            "Does not compare member type graphs, pointee types, callbacks or code.",
            "Missing private types have no independent validation from vmlinux BTF.",
        ],
    )
    print(json.dumps(report, indent=2))
    if not report["passed_shared_layout_check"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
