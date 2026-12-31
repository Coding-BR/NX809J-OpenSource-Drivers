#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build a partial SM8850 sched-walt object for offline source comparison."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import urllib.request

from elftools.elf.elffile import ELFFile
from compare_ledtrig_functions import inspect

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-sched-walt-source-review"
LINEAGE = ROOT / "references/nx809j-sched-walt-lineage"
OLD = "#if (!IS_ENABLED(CONFIG_OPLUS_FEATURE_SCHED_EXT))\n\tif (!cluster->enable)\n#else\n\tif (!cluster->enable || scx_enabled())\n\t\treturn cluster->num_cpus;\n#endif"
NEW = "#if (!IS_ENABLED(CONFIG_OPLUS_FEATURE_SCHED_EXT))\n\tif (!cluster->enable)\n#else\n\tif (!cluster->enable || scx_enabled())\n#endif\n\t\treturn cluster->num_cpus;"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def elf_info(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
        return {
            "function_symbols": sum(s["st_info"]["type"] == "STT_FUNC"
                                    and isinstance(s["st_shndx"], int) for s in symbols),
            "undefined": {s.name for s in symbols if s.name and s["st_shndx"] == "SHN_UNDEF"},
        }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--variant", choices=("oneplus", "hybrid", "lineage", "nbia"), default="oneplus")
    p.add_argument("--lineage-source", type=Path,
                   help="Optional local LineageOS tree, verified against the pinned manifest")
    a = p.parse_args()
    config = json.loads((REF / "build.json").read_text())
    manifest = json.loads((REF / "source-manifest.json").read_text())
    if sha(a.stock) != config["stock_sha256"]:
        raise SystemExit("Stock hash mismatch")
    compiler = subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]
    if config["clang_build"] not in compiler:
        raise SystemExit("Required Android Clang build unavailable")
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    stage = out / "source"
    lineage_manifest = json.loads((LINEAGE / "source-manifest.json").read_text())
    if a.variant == "lineage":
        revision = lineage_manifest["revision"]
        for entry in lineage_manifest["files"]:
            path = Path(entry["path"])
            if path.is_absolute() or ".." in path.parts:
                raise SystemExit("Invalid source path")
            if a.lineage_source:
                data = (a.lineage_source / path).read_bytes()
            else:
                url = ("https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850/"
                       + revision + "/" + path.as_posix())
                with urllib.request.urlopen(url, timeout=60) as response:
                    data = response.read()
            if hashlib.sha256(data).hexdigest() != entry["sha256"]:
                raise SystemExit("Lineage source hash mismatch: " + str(path))
            dest = stage / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    else:
        for entry in manifest["files"]:
            source = ROOT / entry["local_path"]
            if sha(source) != entry["sha256"]:
                raise SystemExit("Source hash mismatch: " + entry["path"])
            dest = stage / entry["path"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
    walt = stage / "kernel/sched/walt"
    if a.variant == "lineage":
        replacements = [
            ("walt.c", "register_trace_android_rvh___set_task_cpu(",
             "register_trace_android_rvh_set_task_cpu("),
            ("sysctl.c", "GENMASK_TYPE(u32, (MAX_CLUSTERS * MAX_CPUS_PER_CLUSTER)-1, 0)",
             "((u32)GENMASK((MAX_CLUSTERS * MAX_CPUS_PER_CLUSTER)-1, 0))"),
        ]
        for name, old, new in replacements:
            path = walt / name
            text = path.read_text()
            if text.count(old) != 1:
                raise SystemExit("Unexpected Lineage source: " + name)
            path.write_text(text.replace(old, new))
    else:
        ctl = walt / "core_ctl.c"
        text = ctl.read_text()
        if text.count(OLD) != 1:
            raise SystemExit("Unexpected core_ctl source")
        ctl.write_text(text.replace(OLD, NEW))
        if a.variant in ("hybrid", "nbia"):
            subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                            str(LINEAGE / "oneplus-hybrid.patch")], cwd=stage, check=True)
    names = list(config["module_sources"])
    if a.variant == "nbia":
        for name in ("nbia_ring.h", "nbia_ring.c", "nbia_boost.h", "nbia_boost.c", "nbia_task.h", "nbia_task.c", "nbia_affinity.h", "nbia_affinity.c", "nbia_controls.h", "nbia_controls.c", "nbia_migrate.h", "nbia_migrate.c", "nbia_restore.h", "nbia_restore.c", "nbia_scp_controls.h", "nbia_scp_controls.c", "nbia_priority.h", "nbia_priority.c", "nbia_wakeup.h", "nbia_wakeup.c", "nbia_sysfs_extra.h", "nbia_sysfs_extra.c", "nbia_scp_config.c", "nbia_scp_work.c", "nbia_scp_work.h", "nbia_init.c", "nbia_init.h", "nbia_safg.c", "nbia_safg.h", "nbia_trace.c", "nbia_trace.h"):
            shutil.copyfile(ROOT / "variants/nbia-reconstruction/sched-walt" / name, walt / name)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-update-history.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-fork.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-init.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "safg-map.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-trace.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-ilb.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-setcpu.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-predicted-demand.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-rotation.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-giant-capacity.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-core-need.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-inject-sleep.patch")], cwd=stage, check=True)
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                        str(LINEAGE / "nbia-safg-tick-init.patch")], cwd=stage, check=True)
        names.extend(("nbia_ring", "nbia_boost", "nbia_task", "nbia_affinity", "nbia_controls", "nbia_migrate", "nbia_restore", "nbia_scp_controls", "nbia_priority", "nbia_wakeup", "nbia_sysfs_extra", "nbia_scp_config", "nbia_scp_work", "nbia_init", "nbia_safg", "nbia_trace"))
    if not all(re.fullmatch(r"[a-z0-9_-]+", n) for n in names):
        raise SystemExit("Invalid source list")
    extra = " -DCONFIG_SCHED_WALT_NR_CPUS=8" if a.variant == "lineage" else ""
    if a.variant == "nbia":
        # The stock module calls socinfo_get_id_string. The prepared kernel
        # config lacks the provider, so its header otherwise folds all SoC
        # branches away. This override is for offline object review only.
        extra += " -DCONFIG_QCOM_SOCINFO=1"
    (walt / "Makefile").write_text(
        "obj-m += sched-walt.o\n"
        "sched-walt-y := " + " ".join(n + ".o" for n in names) + "\n"
        f"ccflags-y += -I$(src) -I$(src)/.. -I$(src)/../../../include -I{a.kernel_source.resolve()} "
        f"-I{a.kernel_source.resolve()}/kernel/sched -DCONFIG_SCHED_WALT=1 -Wno-error=unused-function{extra}\n")
    build = out / "kernel-out"
    shutil.copytree(a.kernel_out, build, symlinks=True)
    command = ["make", "-j4", "-C", str(a.kernel_source.resolve()), "O=" + str(build),
               "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
               "KBUILD_SYMTYPES=1", "CONFIG_DEBUG_INFO_BTF=",
               "CONFIG_DEBUG_INFO_BTF_MODULES=",
               "KCFLAGS=" + " ".join("-ffile-prefix-map=" + str(path) + "=" + target
                   for path, target in ((stage, "/nx809j-walt"), (build, "/nx809j-build"),
                                        (a.kernel_source.resolve(), "/nx809j-kernel"))),
               "M=" + str(walt), "sched-walt.o"]
    with (out / "build.log").open("w") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    obj = walt / "sched-walt.o"
    stock_info, candidate_info = elf_info(a.stock), elf_info(obj)
    functions = inspect(str(a.stock))
    candidate = inspect(str(obj))
    common = functions.keys() & candidate.keys()
    raw = sorted(n for n in common if functions[n]["raw_sha256"] == candidate[n]["raw_sha256"])
    normalized = sorted(n for n in common if
                        functions[n]["normalized_internal_calls_sha256"] ==
                        candidate[n]["normalized_internal_calls_sha256"])
    branch_matches = sorted(n for n in common if functions[n]["external_branches"] ==
                            candidate[n]["external_branches"] and
                            functions[n]["indirect_calls"] == candidate[n]["indirect_calls"])
    stock_exports = dict((n, c) for c, n in (line.split() for line in subprocess.check_output(
        ["modprobe", "--show-exports", str(a.stock.resolve())], text=True).splitlines()))
    exports = {}
    for name in names:
        cmd = (walt / ("." + name + ".o.cmd")).read_text()
        for symbol, crc in re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd, re.M):
            if symbol in exports and exports[symbol] != crc:
                raise SystemExit("Conflicting export CRC: " + symbol)
            exports[symbol] = crc
    report = {
        "state": "partial_object_diagnostic", "device_test": False, "installed": False,
        "stock_sha256": sha(a.stock), "object_sha256": sha(obj),
        "source_manifest_sha256": sha(REF / "source-manifest.json"),
        "build_config_sha256": sha(REF / "build.json"), "compiler": compiler,
        "stock_function_symbols": stock_info["function_symbols"],
        "candidate_function_symbols": candidate_info["function_symbols"],
        "stock_unique_function_names": len(functions), "candidate_unique_function_names": len(candidate),
        "shared_function_names": len(common), "raw_matches": len(raw),
        "normalized_internal_call_matches": len(normalized),
        "raw_and_branch_matches": len(set(raw) & set(branch_matches)),
        "normalized_and_branch_matches": len(set(normalized) & set(branch_matches)),
        "stock_only_functions": sorted(functions.keys() - candidate.keys()),
        "candidate_only_functions": sorted(candidate.keys() - functions.keys()),
        "raw_differences": sorted(functions.keys() - set(raw)),
        "normalized_differences": sorted(functions.keys() - set(normalized)),
        "stock_only_imports": sorted(stock_info["undefined"] - candidate_info["undefined"]),
        "candidate_only_imports": sorted(candidate_info["undefined"] - stock_info["undefined"]),
        "stock_export_crcs": stock_exports, "source_export_crcs": exports,
        "matching_stock_export_crcs": sum(exports.get(n) == c for n, c in stock_exports.items()),
        "sched_walt_oscillate": {
            "raw_match": "sched_walt_oscillate" in raw,
            "source_crc": exports.get("sched_walt_oscillate"),
            "stock_crc": stock_exports.get("sched_walt_oscillate")},
        "limitations": [
            "Linked relocatable object only. No verified loadable module or complete import CRC audit.",
            "Source comparison by unique function name collapses duplicate symbol names.",
            "Raw code hashes and branch counts do not prove data, relocation or runtime equivalence.",
            "Nubia-specific scheduler functions and tracepoints remain missing.",
            "Optional WALT stats and OPLUS features are disabled. The core_ctl conditional was corrected."
        ]
    }
    if a.variant != "oneplus":
        report["variant"] = a.variant
        report["lineage_manifest_sha256"] = sha(LINEAGE / "source-manifest.json")
        report["hybrid_patch_sha256"] = (sha(LINEAGE / "oneplus-hybrid.patch")
                                          if a.variant in ("hybrid", "nbia") else None)
        report["limitations"][-1] = (
            "Optional WALT stats and OPLUS features are disabled. "
            + ("Two functions were transplanted from LineageOS."
               if a.variant in ("hybrid", "nbia") else
               "LineageOS hook name and 24-bit mask expression were adapted for this kernel."))
    if a.variant == "nbia":
        report["diagnostic_config_overrides"] = ["CONFIG_QCOM_SOCINFO=1"]
        report["nbia_source_sha256"] = {
            name: sha(ROOT / "variants/nbia-reconstruction/sched-walt" / name)
            for name in ("nbia_ring.h", "nbia_ring.c", "nbia_boost.h", "nbia_boost.c", "nbia_task.h", "nbia_task.c", "nbia_affinity.h", "nbia_affinity.c", "nbia_controls.h", "nbia_controls.c", "nbia_migrate.h", "nbia_migrate.c", "nbia_restore.h", "nbia_restore.c", "nbia_scp_controls.h", "nbia_scp_controls.c", "nbia_priority.h", "nbia_priority.c", "nbia_wakeup.h", "nbia_wakeup.c", "nbia_sysfs_extra.h", "nbia_sysfs_extra.c", "nbia_scp_config.c", "nbia_scp_work.c", "nbia_scp_work.h", "nbia_init.c", "nbia_init.h", "nbia_safg.c", "nbia_safg.h", "nbia_trace.c", "nbia_trace.h")
        }
        report["limitations"][3] = "All stock unique function names are present in this NBIA object. Behavioral and trace delivery differences remain."
        report["nbia_core_need_patch_sha256"] = sha(LINEAGE / "nbia-core-need.patch")
        report["nbia_inject_sleep_patch_sha256"] = sha(LINEAGE / "nbia-inject-sleep.patch")
        report["nbia_safg_tick_init_patch_sha256"] = sha(LINEAGE / "nbia-safg-tick-init.patch")
        report["nbia_giant_capacity_patch_sha256"] = sha(LINEAGE / "nbia-giant-capacity.patch")
        report["nbia_rotation_patch_sha256"] = sha(LINEAGE / "nbia-rotation.patch")
        report["nbia_predicted_demand_patch_sha256"] = sha(LINEAGE / "nbia-predicted-demand.patch")
        report["nbia_setcpu_patch_sha256"] = sha(LINEAGE / "nbia-setcpu.patch")
        report["nbia_ilb_patch_sha256"] = sha(LINEAGE / "nbia-ilb.patch")
        report["nbia_trace_patch_sha256"] = sha(LINEAGE / "nbia-trace.patch")
        report["safg_map_patch_sha256"] = sha(LINEAGE / "safg-map.patch")
        report["nbia_init_patch_sha256"] = sha(LINEAGE / "nbia-init.patch")
        report["nbia_update_history_patch_sha256"] = sha(LINEAGE / "nbia-update-history.patch")
        report["nbia_fork_patch_sha256"] = sha(LINEAGE / "nbia-fork.patch")
        report["limitations"].append(
            "NBIA initialization is a safety-oriented candidate. Full hook lifecycle and kernel event delivery remain unverified.")
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("state", "raw_matches",
          "normalized_internal_call_matches", "matching_stock_export_crcs")}, sort_keys=True))


if __name__ == "__main__":
    main()
