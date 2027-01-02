#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the EVA open type closure to saved kernel BTF, retaining name collisions."""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

from compare_btf_symbol_closure import closure, compare, load_btf


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def path_to(lines, root, target):
    queue, seen = deque([[root]]), set()
    while queue:
        path = queue.popleft()
        name = path[-1]
        if name in seen:
            continue
        seen.add(name)
        if name == target:
            return path
        for ref in re.findall(r"\b[setu]#[A-Za-z_][A-Za-z0-9_]*", lines.get(name, "")):
            if ref in lines and ref not in seen:
                queue.append(path + [ref])
    return []


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("object", "device-btf", "generator", "stock", "scmi-source", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if sha(a.scmi_source) != "26d22d3978332619d55b7a093f0978229529f700d1bcb2a0c3e899922c0eef92":
        raise ValueError("Unexpected Linux v6.12.23 SCMI reference")
    symbol = "msm_cvp_open"
    with tempfile.TemporaryDirectory(prefix="nx809j-eva-btf-") as tmp:
        symtypes, btf = Path(tmp) / "core.symtypes", Path(tmp) / "core.btf"
        generated = subprocess.run([str(a.generator), "-s", "-T", str(symtypes), str(a.object)],
                                   input=symbol + "\n", text=True, capture_output=True, check=True)
        m = re.fullmatch(r"#SYMVER " + symbol + r" (0x[0-9a-f]+)\s*", generated.stdout)
        if not m:
            raise ValueError("Missing source-generated CRC")
        subprocess.run(["pahole", "--btf_encode_detached=" + str(btf), str(a.object)], check=True)
        lines, reachable = closure(symtypes.read_text(), symbol)
        result = compare(lines, reachable, load_btf(btf), load_btf(a.device_btf))
        stock_versions = subprocess.check_output(["modprobe", "--show-exports", str(a.stock)], text=True)
        stock_crc = {name: crc for crc, name in (line.split() for line in stock_versions.splitlines())}[symbol]
        differences = [{key: item.get(key) for key in
                        ("type", "layout_equal", "reference_visibility_only",
                         "candidate_sizes", "device_sizes")} for item in result["different"]]
        clock = next((x for x in result["different"] if x["type"] == "s#clock_info"), None)
        device_members = [] if not clock else [x["device"][0] for x in clock["member_differences"]
                                                if x.get("device")]
        scmi = a.scmi_source.read_text()
        clock_source_match = bool(device_members) and all(
            re.search(r"\b" + re.escape(name) + r"\b", scmi[scmi.index("struct clock_info {"):
                      scmi.index("\n};", scmi.index("struct clock_info {"))])
            for name in device_members)
        report = {
            "symbol": symbol, "stock_sha256": sha(a.stock), "object_sha256": sha(a.object),
            "device_btf_sha256": sha(a.device_btf), "generator_sha256": sha(a.generator),
            "source_crc": m[1], "stock_crc": stock_crc,
            "reachable_references": len(reachable), "matching_types": len(result["matching"]),
            "different_types": differences, "device_unobserved": result["device_unobserved"],
            "candidate_unobserved": result["candidate_unobserved"], "ambiguous": result["ambiguous"],
            "clock_info_source_path": path_to(lines, symbol, "s#clock_info"),
            "device_clock_info_members": device_members,
            "device_clock_info_members_present_in_scmi_source": clock_source_match,
            "scmi_reference": {"revision": "v6.12.23", "license": "GPL-2.0",
                "sha256": sha(a.scmi_source),
                "url": "https://github.com/gregkh/linux/blob/v6.12.23/drivers/firmware/arm_scmi/clock.c"},
            "scope": "Name-based kernel BTF comparison. Same-name private types may be unrelated. "
                     "The device module's own type graph is unavailable and the export CRC remains unresolved."
        }
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
