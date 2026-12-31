#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the full diagnostic IPA module and its QCACLD3-scoped functions."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from assemble_source_module_symvers import versions
from audit_qcacld3_ipa_objects import functions, references, jump_table_proof
from compare_module_kcfi import inspect as kcfi


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def audit(stock, candidate, scope):
    names = set(json.loads(scope.read_text())["symbols"])
    if len(names) != 28:
        raise ValueError("Unexpected scoped symbol count")
    old, new = functions(stock), functions(candidate)
    ta, tb = kcfi(stock), kcfi(candidate)
    ra, rb = references(stock, names), references(candidate, names)
    modem_names = {"ipa3_wwan_init", "ipa3_wwan_cleanup"}
    modem_a, modem_b = references(stock, modem_names), references(candidate, modem_names)
    modem_literal = ("literal", b"mpss".hex())
    modem_refs = {}
    for name in sorted(modem_names):
        a = [r for r in modem_a[name] if r[2] == modem_literal]
        b = [r for r in modem_b[name] if r[2] == modem_literal]
        if not a or a != b:
            raise ValueError("Local modem name mismatch: " + name)
        modem_refs[name] = dict(matching_relocations=len(a), literal="mpss")
    scoped = {}
    for name in sorted(names):
        table = jump_table_proof(stock, candidate, ra[name], rb[name], new[name][0][0]) if name == "ipa_setup_sys_pipe" else None
        scoped[name] = dict(raw_match=old[name] == new[name],
                            kcfi_match=bool(ta.get(name) and ta.get(name) == tb.get(name)),
                            direct_match=ra[name] == rb[name] and not any(t[0] == "unresolved" for _, _, t in ra[name]),
                            table_proof=table)
    v = {}
    for flag in ("--show-modversions", "--show-exports"):
        a, b = versions(stock, flag), versions(candidate, flag)
        v[flag] = dict(stock=len(a), candidate=len(b), matching=sum(b.get(n) == c for n, c in a.items()),
                       stock_only=sorted(a.keys() - b.keys()), candidate_only=sorted(b.keys() - a.keys()),
                       differences=sorted(n for n in a.keys() & b.keys() if a[n] != b[n]))
    metadata = {}
    for field in ("license", "vermagic", "depends"):
        def info(path):
            return subprocess.check_output(["modinfo", "-F", field, str(path)], text=True).strip()
        a, b = info(stock), info(candidate)
        same = set(a.split(",")) == set(b.split(",")) if field == "depends" else a == b
        metadata[field] = dict(stock=a, candidate=b, match=same, order_match=a == b)
    shared = old.keys() & new.keys()
    tags = ta.keys() & tb.keys()
    return dict(state="offline_full_ipa_diagnostic", stock_sha256=sha(stock), candidate_sha256=sha(candidate),
                scope_sha256=sha(scope), diagnostic_stock_import_crcs=True, installed=False, hardware_tested=False,
                versions=v, metadata=metadata, scoped_symbols=scoped,
                local_modem_references=modem_refs,
                functions=dict(stock_unique=len(old), candidate_unique=len(new), shared=len(shared),
                               raw_matches=sum(old[n] == new[n] for n in shared),
                               raw_differences=sorted(n for n in shared if old[n] != new[n]),
                               stock_only=sorted(old.keys() - new.keys()), candidate_only=sorted(new.keys() - old.keys())),
                kcfi=dict(shared=len(tags), matches=sum(ta[n] == tb[n] for n in tags)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "scope", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    result = audit(a.stock, a.candidate, a.scope)
    with a.output.open("x") as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write("\n")
    print("Scoped raw matches", sum(r["raw_match"] for r in result["scoped_symbols"].values()))


if __name__ == "__main__":
    main()
