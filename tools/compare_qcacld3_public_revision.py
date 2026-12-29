#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected local QCACLD3 functions with a pinned public 152V revision."""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import re
import urllib.request

REV = "f2ecb6a09ea56bd8ec9a0bfd2e97f45e200ab322"
BASE = ("https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850-modules/"
        + REV + "/qcom/opensource/wlan/qcacld-3.0/")
FILES = {
    "components/dp/core/src/wlan_dp_main.c": ["dp_direct_link_init"],
    "components/dp/core/src/wlan_dp_rx_fst.c": ["dp_fisa_cfg_init"],
    "components/dp/core/src/wlan_dp_fisa_rx.c": ["dp_fisa_calc_flow_stats_avg"],
    "components/dp/core/src/wlan_dp_bus_bandwidth.c": ["dp_pld_request_bus_bandwidth"],
    "core/hdd/src/wlan_hdd_cfg80211.c": [
        "hdd_set_channel_width", "hdd_config_tx_rx_nss_per_band",
        "wlan_hdd_cfg80211_wifi_configuration_get"],
    "components/dp/core/inc/wlan_dp_priv.h": [],
    "core/mac/inc/qwlan_version.h": [],
}


def function(source, name):
    match = re.search(r"\b" + name + r"\s*\([^;{}]*\)\s*\{", source, re.S)
    if not match:
        raise ValueError("Cannot locate function " + name)
    start, opening = match.start(), match.end() - 1
    tokens = re.compile(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[{}]', re.S)
    depth = 0
    for token in tokens.finditer(source, opening):
        if token[0] == "{":
            depth += 1
        elif token[0] == "}":
            depth -= 1
            if not depth:
                return source[start:token.end()].splitlines()
    raise ValueError("Unclosed function " + name)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True, help="Prepared local qcacld-3.0 directory")
    a = p.parse_args()
    report = {}
    for path, names in FILES.items():
        local = (a.source / path).read_bytes()
        req = urllib.request.Request(BASE + path, headers={"User-Agent": "NX809J-reconstruction-research"})
        with urllib.request.urlopen(req, timeout=30) as response:
            remote = response.read()
        left, right = local.decode().splitlines(), remote.decode().splitlines()
        row = {
            "url": BASE + path,
            "local_sha256": hashlib.sha256(local).hexdigest(),
            "public_sha256": hashlib.sha256(remote).hexdigest(),
            "file_diff_lines": len(list(difflib.unified_diff(left, right))),
            "functions": {},
        }
        for name in names:
            x, y = function(local.decode(), name), function(remote.decode(), name)
            diff = list(difflib.unified_diff(x, y, n=1))
            row["functions"][name] = {"same_source": x == y, "diff_lines": len(diff)}
            if diff:
                row["functions"][name]["diff"] = diff[:80]
        report[path] = row
    print(json.dumps({
        "revision": REV, "scope": "Source comparison only. The public 152V revision differs from the stock 137C version string.",
        "files": report,
    }, indent=2))


if __name__ == "__main__":
    main()
