#!/usr/bin/env python3
"""Audit reported kernel CRCs against Kbuild's recorded full-export versions."""
import argparse
import json
from pathlib import Path
import re


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--validation", type=Path, required=True)
    p.add_argument("--kernel-out", type=Path)
    p.add_argument("--targets", type=Path)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    reports = {}
    targets = set()
    for path in sorted(a.validation.glob("*-import-providers.json")):
        imports = {name: item for name, item in json.loads(path.read_text()).get("imports", {}).items()
                   if item.get("state") == "source_built_kernel"}
        if imports:
            reports[path.name] = imports
            targets.update(str(Path(item["source"]).with_suffix(".o")) for item in imports.values())
    if a.targets:
        a.targets.write_text("\n".join(sorted(targets)) + "\n")
    if not a.kernel_out:
        if not a.targets:
            p.error("--kernel-out or --targets is required")
        return
    if not a.output:
        p.error("--output is required for an audit")
    versions = {}
    results = {}
    for report, imports in reports.items():
        mismatches = {}
        for name, item in imports.items():
            obj = a.kernel_out / Path(item["source"]).with_suffix(".o")
            cmd = obj.with_name("." + obj.name + ".cmd")
            if cmd not in versions:
                versions[cmd] = (dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-fA-F]+)$",
                                                 cmd.read_text(), re.MULTILINE))
                                 if cmd.exists() else {})
            actual = versions[cmd].get(name)
            if actual is None or int(actual, 16) != int(item["crc"], 16):
                mismatches[name] = {"reported": item["crc"], "kbuild": actual, "source": item["source"]}
        results[report] = {"checked": len(imports), "mismatches": mismatches}
    bad = sum(len(r["mismatches"]) for r in results.values())
    output = {"scope": "Kernel export CRCs recorded by Kbuild; no device testing",
              "reports": results, "mismatch_count": bad}
    a.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(f"{len(results)} reports, {len(versions)} objects, {bad} mismatches")
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
