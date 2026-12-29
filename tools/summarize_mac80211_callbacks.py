#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Map compared mac80211 operation tables to candidate DWARF field names."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess

TABLES = {
    "mac80211_config_ops": "cfg80211_ops",
    "ieee80211_ethtool_ops": "ethtool_ops",
    "ieee80211_dataif_ops": "net_device_ops",
    "ieee80211_dataif_8023_ops": "net_device_ops",
    "ieee80211_monitorif_ops": "net_device_ops",
}


def fields(candidate, typename):
    output = subprocess.check_output(["pahole", "-C", typename, str(candidate)], text=True)
    result = {}
    for line in output.splitlines():
        match = re.search(r"\(\*(\w+)\).*?/\*\s*(\d+)\s+(\d+)\s*\*/", line)
        if match:
            name, offset, size = match.groups()
            result[int(offset)] = (name, int(size))
    if not result:
        raise ValueError("No function pointer fields found for " + typename)
    return result


def identify(target):
    if not target:
        return None
    if target[0] in {"STT_FUNC", "external"}:
        return target[1]
    if target[0] == "symbols":
        names = [name for kind, name, *_ in target[1] if kind == "STT_FUNC"]
        return names[0] if len(names) == 1 else None
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--objects", type=Path, required=True)
    parser.add_argument("--functions", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True, help="Candidate ELF with DWARF")
    args = parser.parse_args()
    objects = json.loads(args.objects.read_text())
    functions = json.loads(args.functions.read_text())
    if objects["candidate_sha256"] != functions["candidate_sha256"]:
        raise ValueError("Object and function reports describe different candidates")
    if objects["stock_sha256"] != functions["stock_sha256"]:
        raise ValueError("Object and function reports describe different stock modules")
    object_index = {row["name"]: row for row in objects["objects"]}
    function_index = {row["name"]: row for row in functions["functions"]}
    layouts = {name: fields(args.candidate, name) for name in sorted(set(TABLES.values()))}
    tables = []
    for name, typename in TABLES.items():
        obj = object_index[name]
        if obj["status"] != "normalized_match":
            raise ValueError("Operation table does not match: " + name)
        entries = []
        for offset, typ, target in obj["candidate"][0]["refs"]:
            field, size = layouts[typename].get(offset, (None, None))
            if typ != 257 or size != 8:
                raise ValueError(f"Unexpected pointer layout in {name} at {offset}")
            func = identify(target)
            status = function_index.get(func, {}).get("status", "external_or_unclassified")
            entries.append({"offset": offset, "field": field, "target": func,
                            "function_status": status})
        tables.append({"name": name, "candidate_type": typename, "table_status": obj["status"],
                       "function_status_counts": dict(sorted(Counter(
                           e["function_status"] for e in entries).items())), "entries": entries})
    print(json.dumps({"scope": "Field names come from candidate DWARF. Matching tables establish "
                     "equal data and relocation identities within the audited objects. Function "
                     "status refers to the separate code audit and does not establish runtime behavior.",
                      "stock_sha256": objects["stock_sha256"],
                      "candidate_sha256": objects["candidate_sha256"], "tables": tables}, indent=2))


if __name__ == "__main__":
    main()
