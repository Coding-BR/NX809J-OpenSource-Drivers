#!/usr/bin/env python3
"""Read-only identity and interface checks for the four deployed NX809J drivers."""
import argparse
import json
import subprocess
from pathlib import Path

from device_driver_status import collect

ROOT = Path(__file__).resolve().parents[1]
RECORDS = (
    ("coding-br-deployment.json", "sensor_srcversion", "srcversion"),
    ("imem-deployment.json", "imem_build_id", "module_build_id"),
    ("zlog-exception-deployment.json", "zlog_build_id", "module_build_id"),
    ("zte-stats-info-deployment.json", "stats_build_id", "module_build_id"),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    args = parser.parse_args()
    snapshot = collect(args.adb)

    def root(command):
        return subprocess.check_output(
            [args.adb, "shell", "su -c '" + command + "'"],
            text=True, timeout=20).strip()

    results = {}
    for filename, observed_key, expected_key in RECORDS:
        record = json.loads((ROOT / "validation" / filename).read_text())
        name = record["driver"]
        expected_hash = record["module_sha256"]
        if (snapshot["loaded_modules"].get(name) != "Live"
                or snapshot["vendor_module_sha256"].get(name + ".ko") != expected_hash
                or snapshot.get(observed_key) != record[expected_key]):
            raise SystemExit("Identity check failed: " + name)
        results[name] = {"live": True, "file_sha256": expected_hash,
                         "runtime_identity_matches": True}

    for sensor in ("accel", "gyro"):
        for field in ("enable", "x", "y", "z"):
            path = f"/sys/class/sensors_sensitivity/{sensor}/{sensor}_{field}"
            value = root("cat " + path)
            int(value)
    imem = {}
    for field in ("board_id", "ddr_id"):
        a = root("cat /proc/vendor_imem/" + field)
        b = root("cat /proc/driver/" + field)
        if not a or a != b:
            raise SystemExit("IMEM interface mismatch: " + field)
        imem[field] = a
    for symbol, module in (("request_board_id", "zte_imem_info"),
                           ("zlog_write_internal", "zlog_exception")):
        lines = root("grep " + symbol + " /proc/kallsyms")
        if not any((" T " + symbol + "\t[" + module + "]") in line
                   for line in lines.splitlines()):
            raise SystemExit("Missing exported function: " + symbol)
    removed = root("test ! -e /data/adb/modules/nx809j_imem_probe && "
                   "test ! -e /sys/module/nx809j_imem_probe && echo yes") == "yes"
    if not removed:
        raise SystemExit("IMEM Magisk probe is still present")
    print(json.dumps({"drivers": results, "sensor_sysfs_read": "PASS",
                      "imem_interfaces": imem, "exported_functions": "PASS",
                      "imem_magisk_probe_removed": removed,
                      "scope": "Read-only identity and interface checks"}, indent=2))


if __name__ == "__main__":
    main()
