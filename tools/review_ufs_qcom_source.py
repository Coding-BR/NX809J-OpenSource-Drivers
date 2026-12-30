#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile a pinned UFS host source object for offline comparison only."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import re
import subprocess

from elftools.elf.elffile import ELFFile
from compare_ledtrig_functions import inspect

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references/nx809j-ufs-qcom-source-review/sources.json"
STOCK_SHA256 = "30b5cae74d52ecf570d0015ff55d679c8757bcc1b90bede1a15e6a7cd7e5cd68"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def undefined(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        return {s.name for s in elf.get_section_by_name(".symtab").iter_symbols()
                if s["st_shndx"] == "SHN_UNDEF" and s.name}


def extract_function(text, name):
    """Locate a single static C function while ignoring comments and literals."""
    token = r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
    masked = re.sub(token, lambda m: re.sub(r"[^\n]", " ", m.group()), text, flags=re.S)
    pattern = r"^static\b[^{};]*?\b" + re.escape(name) + r"\s*\([^{};]*\)\s*\{"
    matches = list(re.finditer(pattern, masked, re.M))
    if len(matches) != 1:
        raise SystemExit("Expected one function definition: " + name)
    start, pos, depth = matches[0].start(), matches[0].end(), 1
    while depth and pos < len(masked):
        if masked[pos] == "{":
            depth += 1
        elif masked[pos] == "}":
            depth -= 1
        pos += 1
    if depth:
        raise SystemExit("Unterminated function: " + name)
    return start, pos


def apply_adaptation(out):
    spec = json.loads(MANIFEST.with_name("adaptations.json").read_text())
    excerpt = ROOT / spec["excerpt_path"]
    if sha(excerpt) != spec["excerpt_sha256"]:
        raise SystemExit("Adaptation excerpt hash mismatch")
    source = out / "ufs-qcom.c"
    text = source.read_text()
    start_marker = "static void ufs_qcom_set_sched_boost("
    end_marker = "\nstatic void ufs_qcom_cpufreq_dwork("
    if text.count(start_marker) != 1 or text.count("ufs_qcom_set_sched_boost(") != 4:
        raise SystemExit("Unexpected source layout for adaptation")
    start = text.index(start_marker)
    end = text.index(end_marker, start)
    replacement = excerpt.read_text().split("\n", 1)[1].rstrip()
    text = text[:start] + replacement + "\n" + text[end:]
    text = text.replace("ufs_qcom_set_sched_boost(", "ufs_qcom_toggle_pri_affinity(")
    for entry in spec.get("functions", []):
        fragment = ROOT / entry["path"]
        if sha(fragment) != entry["sha256"]:
            raise SystemExit("Function excerpt hash mismatch: " + entry["name"])
        start, end = extract_function(text, entry["name"])
        replacement = fragment.read_text().split("\n", 1)[1].rstrip()
        text = text[:start] + replacement + text[end:]
    source.write_text(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "output", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--functions-report", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    if sha(args.stock) != STOCK_SHA256:
        raise SystemExit("Stock module hash mismatch")
    sources = json.loads(MANIFEST.read_text())
    for item in sources:
        path = ROOT / item["path"]
        if sha(path) != item["sha256"]:
            raise SystemExit("Source hash mismatch: " + item["path"])
    out.mkdir(parents=True)
    for item in sources:
        dest = out / item["target"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / item["path"], dest)
    apply_adaptation(out)
    trace = out / "ufs-qcom-trace.h"
    contents = trace.read_text()
    old = "#define TRACE_INCLUDE_PATH ../../drivers/ufs/host"
    if contents.count(old) != 1:
        raise SystemExit("Unexpected trace include path")
    trace.write_text(contents.replace(old, "#define TRACE_INCLUDE_PATH ."))
    (out / "review.h").write_text(
        '#include <linux/types.h>\n#include "include/ufs/ufs_quirks.h"\n')
    (out / "Makefile").write_text(
        "obj-m += ufs-qcom.o\n"
        "ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -include $(src)/review.h\n"
        "ccflags-y += -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_SCHED_WALT=1 -DCONFIG_SCSI_UFS_CRYPTO_QTI=1\n")
    cmd = ["make", "-C", str(args.kernel_source.resolve()),
           "O=" + str(args.kernel_out.resolve()), "ARCH=arm64", "LLVM=1",
           "KBUILD_GENDWARFKSYMS_STABLE=1", "M=" + str(out), "ufs-qcom.o"]
    with (out / "build.log").open("w") as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    obj = out / "ufs-qcom.o"
    stock, candidate = inspect(args.stock), inspect(obj)
    shared = sorted(stock.keys() & candidate.keys())
    raw = [n for n in shared if stock[n]["raw_sha256"] == candidate[n]["raw_sha256"]
           and stock[n]["external_branches"] == candidate[n]["external_branches"]]
    normalized = [n for n in shared if
                  stock[n]["normalized_internal_calls_sha256"] ==
                  candidate[n]["normalized_internal_calls_sha256"]
                  and stock[n]["external_branches"] == candidate[n]["external_branches"]]
    if args.functions_report:
        rows = {name: {"stock": stock.get(name), "candidate": candidate.get(name)}
                for name in sorted(stock.keys() | candidate.keys())}
        args.functions_report.parent.mkdir(parents=True, exist_ok=True)
        args.functions_report.write_text(json.dumps(rows, indent=2, sort_keys=True) + "\n")
    a, b = undefined(args.stock), undefined(obj)
    report = dict(module="ufs-qcom", state="partial_diagnostic",
                  stock_sha256=sha(args.stock), object_sha256=sha(obj),
                  source_manifest=str(MANIFEST.relative_to(ROOT)),
                  adaptations=str(MANIFEST.with_name("adaptations.json").relative_to(ROOT)),
                  configuration_assumptions=["CONFIG_IPC_LOGGING=1", "CONFIG_QCOM_MINIDUMP=1", "CONFIG_SCHED_WALT=1",
                                             "CONFIG_SCSI_UFS_CRYPTO_QTI=1"],
                  build_scope="ARM64 object only; no module link, CRC validation or device test",
                  comparison_scope="Named ELF function bytes and direct external branches; normalized comparison also replaces internal function branches by name",
                  source_function_count=len(candidate), stock_function_count=len(stock),
                  shared_function_count=len(shared), raw_and_external_match_count=len(raw),
                  normalized_and_external_match_count=len(normalized),
                  stock_only_functions=sorted(stock.keys() - candidate.keys()),
                  source_only_functions=sorted(candidate.keys() - stock.keys()),
                  source_only_imports=sorted(b - a), stock_only_imports=sorted(a - b),
                  device_test=False)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in (
        "shared_function_count", "raw_and_external_match_count",
        "normalized_and_external_match_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
