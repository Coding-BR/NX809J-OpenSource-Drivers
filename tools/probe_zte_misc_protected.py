#!/usr/bin/env python3
"""Read-only ADB probe for protected zte_misc development."""
import argparse
import datetime
import json
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--serial")
    args = parser.parse_args()
    adb = [args.adb] + (["-s", args.serial] if args.serial else [])

    def shell(command):
        return subprocess.check_output(adb + ["shell", command], text=True,
                                       timeout=20).strip().replace("\r", "")

    identity = shell("id -u")
    config = shell(
        'zcat /proc/config.gz | grep -E "^CONFIG_(TREE_SRCU|TINY_SRCU|CFI_CLANG|'
        'MODULE_UNLOAD|MODVERSIONS|GENDWARFKSYMS|MODULE_SIG_PROTECT|KASAN|'
        'KASAN_HW_TAGS|KCSAN|PROVE_LOCKING|DEBUG_LOCK_ALLOC)(=|_)|'
        '^# CONFIG_(KCSAN|PROVE_LOCKING|DEBUG_LOCK_ALLOC) is not set"'
    ).splitlines()
    modules = {}
    for name in ("zte_misc", "zte_charger_policy", "zlog_test", "qti_battery_charger"):
        fields = {}
        for field in ("initstate", "refcnt", "taint"):
            value = shell(f'if [ -r /sys/module/{name}/{field} ]; then '
                          f'cat /sys/module/{name}/{field}; fi')
            fields[field] = value or None
        holders = shell(f'if [ -d /sys/module/{name}/holders ]; then '
                        f'ls /sys/module/{name}/holders; fi')
        fields["holders"] = holders.splitlines() if holders else []
        modules[name] = fields
    result = {
        "observed_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "root_uid": identity,
        "model": shell("getprop ro.product.model"),
        "build_type": shell("getprop ro.build.type"),
        "kernel_release": shell("uname -r"),
        "selinux": shell("getenforce"),
        "modules_disabled": shell("cat /proc/sys/kernel/modules_disabled"),
        "sig_enforce": shell("cat /sys/module/module/parameters/sig_enforce"),
        "config": config,
        "modules": modules,
        "device_writes": False,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
