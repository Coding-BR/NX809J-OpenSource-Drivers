#!/usr/bin/env python3
"""Run upstream host harnesses locally without Docker or device access."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "drivers"
OUT = ROOT / ".build"
NAMES = """nx809j_sensor_probe nx809j_imem_probe zlog_common zlog_exception zte_charger_policy zte_fingerprint
zte_imem_info zte_ir zte_led zte_misc zte_power_supply zte_ramdisk_reboot
zte_reboot_ext zte_sensor_sensitivity zte_stats_info zte_tpd""".split()


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return {"command": list(map(str, cmd)), "returncode": p.returncode,
            "stdout": p.stdout, "stderr": p.stderr}


def main():
    OUT.mkdir(exist_ok=True)
    results = []
    for name in NAMES:
        source = SOURCE / name / "tests/host_test.c"
        if not source.exists():
            results.append({"driver": name, "status": "NO_HARNESS"})
            continue
        runs = []
        for cycle in ("a", "b"):
            binary = OUT / "bin" / (name + "-" + cycle)
            binary.parent.mkdir(exist_ok=True)
            compile_result = run(["clang", "-std=gnu11", "-O2", "-Wall",
                "-Wextra", "-Werror", "-Wno-unused-parameter",
                "-Wno-missing-field-initializers", "-Wno-sign-compare",
                str(source), "-o", str(binary)])
            result = {"compile": compile_result}
            if compile_result["returncode"] == 0:
                result["sha256"] = sha(binary)
                result["test"] = run([str(binary)])
            runs.append(result)
        passed = all(x.get("test", {}).get("returncode") == 0 for x in runs)
        results.append({"driver": name, "status": "PASS" if passed else "FAIL",
                        "same_binary": len({x.get("sha256") for x in runs}) == 1
                                       and "sha256" in runs[0],
                        "runs": runs})
        print(name, results[-1]["status"])
    (OUT / "host-results.json").write_text(json.dumps(results, indent=2) + "\n")
    return int(any(x["status"] == "FAIL" for x in results))


if __name__ == "__main__":
    raise SystemExit(main())
