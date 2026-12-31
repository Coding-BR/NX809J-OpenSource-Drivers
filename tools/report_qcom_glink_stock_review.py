#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the GLINK stock-behavior diagnostic with the original ELF."""
import argparse
import hashlib
import json
from pathlib import Path

from compare_ledtrig_functions import inspect as functions
from compare_module_kcfi import inspect as kcfi
from compare_module_versions import compare, versions
from compare_symbol_order_runtime import compare as runtime


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("stock","candidate","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    old,new=functions(a.stock),functions(a.candidate)
    changed=sorted(n for n in old.keys() | new.keys() if old.get(n)!=new.get(n))
    if len(old)!=50 or changed:
        raise SystemExit("GLINK function mismatch: "+", ".join(changed))
    a_kcfi,b_kcfi=kcfi(a.stock),kcfi(a.candidate)
    if a_kcfi!=b_kcfi:
        raise SystemExit("GLINK KCFI mismatch")
    ver={kind:compare(versions(a.stock,flag),versions(a.candidate,flag))
         for kind,flag in (("imports","--show-modversions"),("exports","--show-exports"))}
    for kind,count in (("imports",81),("exports",16)):
        row=ver[kind]
        if row["stock_count"]!=count or any(row[k] for k in
                ("stock_only","candidate_only","crc_differences")):
            raise SystemExit("GLINK version mismatch: "+kind)
    sections=runtime(a.stock,a.candidate)
    if not sections["match"]:
        raise SystemExit("GLINK runtime mismatch: "+str([k for k,v in sections["content_sections"].items() if not v]))
    a.output.mkdir()
    for label,data in (("versions",ver),("runtime",sections)):
        (a.output/(label+".json")).write_text(json.dumps(data,indent=2)+"\n")
    name="qcom_glink_is_wakeup"
    report=dict(state="offline_stock_match",stock_sha256=digest(a.stock),
                candidate_sha256=digest(a.candidate),function_count=len(old),
                matching_function_bytes=len(old),import_versions=81,export_versions=16,
                normalized_runtime_match=True,kcfi_prefixes=len(a_kcfi),
                verified_exports={name:dict(crc=versions(a.candidate,"--show-exports")[name],
                    function_sha256=new[name]["raw_sha256"],kcfi=b_kcfi[name])},
                limitations=["Stock-like memory bounds allow the out-of-range cases described in memshare-range.patch.",
                             "Diagnostic only. No device installation or hardware test."],
                device_installation=False,hardware_test=False,signed=False)
    (a.output/"report.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    main()
