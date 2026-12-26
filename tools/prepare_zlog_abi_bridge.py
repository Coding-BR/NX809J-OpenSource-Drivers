#!/usr/bin/env python3
"""Prepare an experimental Kbuild export-version bridge. Never installs a module.

The bridge preserves stock export CRC metadata after a bounded static audit.
It does not establish full ABI compatibility or change function implementations.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
import subprocess

STOCK_SHA256 = "cc84a3119927bc189fb60a2d2d5e339e93e5ab0bb127316a1fd4f4ccfcad8da0"
NAMES = {"zlog_client_notify", "zlog_client_record", "zlog_register_client",
         "zlog_unregister_client", "zlog_reset_client"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "audit", "mod-c", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    audit = json.loads(a.audit.read_text())
    if (sha(a.stock) != STOCK_SHA256 or audit["stock_sha256"] != STOCK_SHA256
            or audit["candidate_sha256"] != sha(a.candidate)
            or set(audit["stock_exports"]) != NAMES
            or set(audit["export_kcfi"]) != NAMES
            or len(audit["consumers"]) != 7
            or audit["callback_kcfi"] != "0xc2a6c845"):
        raise SystemExit("Audit identity or coverage mismatch")
    stock_output = subprocess.check_output(
        ["modprobe", "--show-exports", str(a.stock)], text=True)
    stock_exports = {name: crc for crc, name in
                     (line.split() for line in stock_output.splitlines())}
    if stock_exports != audit["stock_exports"]:
        raise SystemExit("Stock export CRCs do not match the audit")
    generated = subprocess.check_output(
        ["modprobe", "--show-exports", str(a.candidate)], text=True)
    generated = {name: crc for crc, name in
                 (line.split() for line in generated.splitlines())}
    if set(generated) != NAMES:
        raise SystemExit("Unexpected candidate exports")
    content = a.mod_c.read_text()
    pattern = re.compile(r'(SYMBOL_CRC\((\w+),\s*)(0x[0-9a-fA-F]+)(,\s*""\);)')
    seen = set()

    def replace(match):
        name, crc = match.group(2), match.group(3).lower()
        if name not in NAMES or name in seen or crc != generated[name].lower():
            raise ValueError("Unexpected generated CRC " + name)
        seen.add(name)
        return match.group(1) + audit["stock_exports"][name] + match.group(4)

    output = pattern.sub(replace, content)
    inputs = (a.stock, a.candidate, a.audit, a.mod_c)
    if seen != NAMES or a.output.resolve() in {p.resolve() for p in inputs}:
        raise SystemExit("Incomplete CRC set or output would overwrite input")
    a.output.write_text("/* Experimental zlog_common ABI metadata bridge. See audit report. */\n" + output)
    print(json.dumps({"status": "experimental_metadata_bridge",
                      "candidate_sha256_before": sha(a.candidate),
                      "original_export_crcs": generated,
                      "bridged_export_crcs": audit["stock_exports"],
                      "output_sha256": sha(a.output),
                      "full_abi_proven": False}, indent=2))


if __name__ == "__main__":
    main()
