#!/usr/bin/env python3
"""Read-only NX809J CRC collection. Never loads modules or writes to the device."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import shlex
import struct
import subprocess

MODULES = ("zte_power_supply", "qti_battery_charger", "zte_charger_policy")


def run(args, timeout=120):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=timeout).stdout


def note_build_id(data):
    offset = 0
    while offset + 12 <= len(data):
        namesz, descsz, kind = struct.unpack_from("<III", data, offset)
        offset += 12
        name = data[offset:offset + namesz].rstrip(b"\0")
        offset += (namesz + 3) & ~3
        desc = data[offset:offset + descsz]
        offset += (descsz + 3) & ~3
        if name == b"GNU" and kind == 3 and len(desc) == descsz:
            return desc.hex()
    raise ValueError("GNU build ID not found in sysfs note")


def file_build_id(path):
    output = run(["readelf", "-n", str(path)]).decode()
    match = re.search(r"Build ID:\s*([0-9a-fA-F]+)", output)
    if not match:
        raise ValueError(f"GNU build ID not found in {path.name}")
    return match.group(1).lower()


def versions(path, option):
    output = run(["modprobe", option, str(path)]).decode()
    return {name: crc.lower() for crc, name in
            (line.split() for line in output.splitlines() if line.strip())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--serial")
    parser.add_argument("--out", required=True, type=Path, help="New local directory")
    parser.add_argument("--candidate", type=Path, help="Optional local draft module")
    args = parser.parse_args()
    adb = [args.adb] + (["-s", args.serial] if args.serial else [])
    if args.out.exists():
        parser.error("--out must be a new directory")

    def shell(command):
        return run(adb + ["shell", "su -c " + shlex.quote(command)])

    def read_device(path):
        return run(adb + ["exec-out", "su -c " + shlex.quote("cat " + path)])

    model = shell("getprop ro.product.model").decode().strip()
    if model != "NX809J":
        parser.error("Connected device is not NX809J")
    args.out.mkdir(parents=True)
    modules = {}
    for name in MODULES:
        blob = read_device(f"/vendor_dlkm/lib/modules/{name}.ko")
        if not blob.startswith(b"\x7fELF"):
            raise ValueError(f"Device did not return an ELF module for {name}")
        path = args.out / f"{name}.ko"
        path.write_bytes(blob)
        note = read_device(f"/sys/module/{name}/notes/.note.gnu.build-id")
        live_id = note_build_id(note)
        disk_id = file_build_id(path)
        modules[name] = {
            "sha256": hashlib.sha256(blob).hexdigest(),
            "file_build_id": disk_id, "loaded_build_id": live_id,
            "build_id_matches": disk_id == live_id,
            "initstate": shell(f"cat /sys/module/{name}/initstate").decode().strip(),
        }

    stock = versions(args.out / "zte_power_supply.ko", "--show-exports")
    symbols = shell("""awk '$3 ~ /^__crc_/ && $4 == "[zte_power_supply]" { print $3 }' /proc/kallsyms""").decode()
    live_names = {line.removeprefix("__crc_") for line in symbols.splitlines()}
    consumers = {}
    for name in MODULES[1:]:
        imports = versions(args.out / f"{name}.ko", "--show-modversions")
        consumers[name] = {symbol: {"requested": crc, "matches_stock": crc == stock[symbol]}
                           for symbol, crc in imports.items() if symbol in stock}
    candidate = versions(args.candidate, "--show-exports") if args.candidate else {}
    exports = {name: {"file_crc": crc, "live_crc_symbol_present": name in live_names,
                      **({"candidate_crc": candidate.get(name),
                          "matches_candidate": crc == candidate.get(name)}
                         if args.candidate else {})}
               for name, crc in sorted(stock.items())}
    report = {
        "collected_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "model": model, "kernel": shell("uname -r").decode().strip(),
        "modules": modules, "exports": exports, "consumers": consumers,
        "live_crc_values_read": False,
        "limitations": [
            "CRC values are read from the device's on-disk ELF, not live kernel memory.",
            "Sysfs build IDs corroborate module identity but are not full memory hashes.",
            "Consumer requested CRCs are read from their on-disk ELF files.",
            "Kallsyms confirms symbol names only. No addresses are recorded.",
            "No modules were loaded, unloaded, or modified."
        ],
    }
    if args.candidate:
        report["local_candidate"] = {
            "sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
            "export_count": len(candidate),
            "matching_exports": sum(v["matches_candidate"] for v in exports.values()),
            "extra_exports": sorted(candidate.keys() - stock.keys()),
        }
    (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"exports": len(stock), "live_crc_symbols": len(live_names & stock.keys()),
                      "matching_build_ids": sum(m["build_id_matches"] for m in modules.values()),
                      "consumer_imports": {n: len(v) for n, v in consumers.items()},
                      "candidate_crc_matches": sum(v["matches_candidate"] for v in exports.values())
                      if args.candidate else None}, indent=2))


if __name__ == "__main__":
    main()
