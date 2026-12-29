#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check module import CRCs against actual selected module exports and an external table."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess


def module_symbols(path, option):
    run = subprocess.run(["modprobe", option, str(path.resolve())], text=True, capture_output=True)
    if run.returncode:
        if option == "--show-exports" and "No data available" in run.stderr:
            sections = subprocess.check_output(["readelf", "-SW", str(path)], text=True)
            if not any("__ksymtab" in line and "__ksymtab_strings" not in line
                       for line in sections.splitlines()):
                return {}
        raise RuntimeError(run.stderr)
    output = run.stdout
    result = {}
    for line in output.splitlines():
        crc, name = line.split()[:2]
        if name in result:
            raise ValueError("Duplicate symbol " + name)
        result[name] = crc.lower()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", action="append", required=True, metavar="NAME=PATH")
    parser.add_argument("--external-symvers", type=Path, required=True)
    args = parser.parse_args()
    modules, exports, external = {}, {}, {}
    for item in args.module:
        name, path = item.split("=", 1)
        if name in modules:
            raise ValueError("Duplicate module " + name)
        path = Path(path)
        modules[name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                         "imports": module_symbols(path, "--show-modversions"),
                         "exports": module_symbols(path, "--show-exports")}
        for symbol, crc in modules[name]["exports"].items():
            if symbol in exports:
                raise ValueError("Multiple selected providers for " + symbol)
            exports[symbol] = (crc, name)
    for line in args.external_symvers.read_text().splitlines():
        fields = line.split()
        if len(fields) < 3:
            continue
        crc, symbol, provider = fields[:3]
        if symbol in external:
            raise ValueError("Multiple external entries for " + symbol)
        external[symbol] = (crc.lower(), provider)
    def provider_name(provider):
        return Path(provider).name.removesuffix(".ko")
    rows = {}
    for name, module in modules.items():
        selected, other, failures = [], Counter(), []
        for symbol, crc in sorted(module["imports"].items()):
            if symbol in exports:
                actual, provider = exports[symbol]
                selected.append({"symbol": symbol, "expected": crc, "actual": actual,
                                 "provider": provider})
            elif symbol in external:
                actual, provider = external[symbol]
                if provider_name(provider) in modules:
                    failures.append({"symbol": symbol, "expected": crc, "provider": provider,
                                     "reason": "missing_from_selected_provider"})
                    continue
                other[provider] += 1
            else:
                failures.append({"symbol": symbol, "expected": crc, "reason": "missing"})
                continue
            if crc != actual:
                failures.append({"symbol": symbol, "expected": crc, "actual": actual,
                                 "provider": provider, "reason": "crc_mismatch"})
        rows[name] = {"sha256": module["sha256"], "imports": len(module["imports"]),
                      "exports": len(module["exports"]), "selected_provider_imports": selected,
                      "external_provider_counts": dict(sorted(other.items())), "failures": failures}
    print(json.dumps({"scope": "Selected module exports are read from the ELF files. External "
                     "providers come from the supplied diagnostic symvers and may be stock or "
                     "reconstructed. CRC agreement does not prove loadability or behavior.",
                      "external_symvers_sha256": hashlib.sha256(args.external_symvers.read_bytes()).hexdigest(),
                      "modules": rows}, indent=2))
    if any(row["failures"] for row in rows.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
