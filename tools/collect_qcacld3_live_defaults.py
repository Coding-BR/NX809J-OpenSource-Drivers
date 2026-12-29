#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read selected non-secret QCACLD configuration keys from device files."""
import argparse
import json
import re
import shlex
import subprocess

PATHS = ("/vendor/etc/wifi/peach_v2/WCNSS_qcom_cfg.ini",
         "/vendor/firmware/wlan/qca_cld/peach_v2/WCNSS_qcom_cfg.ini")
KEYS = ("enable_sbs", "read_mac_addr_from_mac_file", "gSetMaxTxPowerForBTC",
        "dp_stc_enable", "dp_stc_rtpm_control", "dp_rx_fisa_enable")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    a = p.parse_args()

    def read(command):
        return subprocess.check_output([a.adb, "exec-out", "su", "-c", command],
                                       text=True, timeout=20).strip()

    files = {}
    for path in PATHS:
        digest = read("sha256sum " + path).split()[0]
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("Invalid file hash")
        values = {}
        for key in KEYS:
            # awk emits only numeric values of the exact requested key.
            expr = ("tolower($0) ~ /^[[:space:]]*" + key.lower() +
                    "[[:space:]]*=/ { sub(/^[^=]*=[[:space:]]*/, \"\"); "
                    "sub(/[[:space:]].*$/, \"\"); if ($0 ~ /^(0[xX][0-9a-fA-F]+|[0-9]+)$/) print $0 }")
            output = read("awk " + shlex.quote(expr) + " " + path)
            values[key] = output.splitlines() if output else []
        files[path] = {"sha256": digest, "values": values}
    print(json.dumps({"scope": "Read-only file hashes and selected numeric configuration values. File presence does not prove it was loaded.",
                      "files": files}, indent=2))


if __name__ == "__main__":
    main()
