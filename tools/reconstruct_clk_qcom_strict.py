#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Reproduce the two reviewed clk-qcom source adaptations for offline comparison."""
import argparse
import hashlib
import json
from pathlib import Path

from prepare_clk_qcom_lineage_probe import ROOT, checked, function


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=ROOT / "candidates/boot/clk-qcom-strict")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "references/nx809j-partial-candidates/clk-qcom.json").read_text())
    sources = {e["kernel_path"]: checked(e, "local_path") for e in manifest["sources"]}
    donor = checked(manifest["donor_sources"][0], "local_path").read_text()
    debug_path = "drivers/clk/qcom/clk-debug.c"
    gdsc_path = "drivers/clk/qcom/gdsc.c"
    debug = sources[debug_path].read_text()
    for entry in manifest["source_replacements"]:
        if entry["kernel_path"] == debug_path:
            if debug.count(entry["before"]) != 1:
                raise ValueError("Unexpected debug source")
            debug = debug.replace(entry["before"], entry["after"])
    for name in ("clk_debug_suspend_trace_probe", "clk_debug_exit", "clk_debug_init"):
        old, new = function(debug, name), function(donor, name)
        if debug.count(old) != 1:
            raise ValueError("Ambiguous function: " + name)
        debug = debug.replace(old, new)
    old = ("#ifdef CONFIG_OPLUS_POWERINFO_STANDBY_DEBUG\n"
           "static bool debug_suspend_atomic = true;\n#else\n"
           "static bool debug_suspend_atomic;\n#endif")
    if debug.count(old) != 1:
        raise ValueError("Unexpected atomic flag")
    debug = debug.replace(old, "static bool debug_suspend_atomic = true;")

    gdsc = sources[gdsc_path].read_text()
    changes = [
        ("static int gdsc_poll_status(", "static __always_inline int gdsc_poll_status("),
        ("#define STATUS_POLL_TIMEOUT_US\t1500", "#define STATUS_POLL_TIMEOUT_US\t2000"),
        ('\tif (ret && sc->gds_hw_ctrl) {\n'
         '\t\tpr_warn("%s enable timed out, Re-polling\\n", sc->pd.name);\n'
         '\t\tret = gdsc_poll_status(sc, status);\n\t}\n', ""),
        ("\tif (ret)\n\t\tgdsc_genpd_print_regs(sc);\n", ""),
    ]
    for old, new in changes:
        if gdsc.count(old) != 1:
            raise ValueError("Unexpected GDSC source: " + old[:60])
        gdsc = gdsc.replace(old, new)
    for name, text in ((debug_path, debug), (gdsc_path, gdsc)):
        target = args.output / name
        data = text.encode()
        if args.check:
            if target.read_bytes() != data:
                raise SystemExit("Reconstructed source differs: " + str(target))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        print(name, hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
