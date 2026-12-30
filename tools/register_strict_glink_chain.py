#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Register the local GLINK/remoteproc candidates for strict offline builds."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("qcom_glink", "qcom_glink_smem", "rproc_qcom_common", "qcom_sysmon")
OWNERS = {"qcom_ipc_logging": "nx809j-qcom-ipc-logging-source-abi",
          "smem": "nx809j-smem-source-abi", "qcom_smd": "nx809j-qcom-smd-source-abi",
          "qmi_helpers": "nx809j-qmi-helpers-source-abi"}
for name in NAMES:
    OWNERS[name] = "nx809j-" + name.replace("_", "-") + "-source-abi"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def versions(path):
    text = subprocess.check_output(["modprobe", "--show-modversions", str(path)], text=True)
    return {s: c for c, s in (line.split() for line in text.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kernel-source", type=Path, required=True)
    p.add_argument("--stock-directory", type=Path, required=True)
    args = p.parse_args()
    kernel = args.kernel_source.resolve()
    symbols = defaultdict(list)
    for path in sorted((ROOT / "references").glob("nx809j-*/kernel-providers.json")):
        for item in json.loads(path.read_text()):
            for symbol, crc in item.get("symbols", {}).items():
                symbols[symbol, crc].append((item["kernel_path"], item["sha256"]))
    for symbol, path in {"pm_system_wakeup": "drivers/base/power/wakeup.c",
                         "device_add_groups": "drivers/base/core.c"}.items():
        symbols[symbol, "manual"].append((path, sha(kernel / path)))

    inputs = json.loads((ROOT / "references/nx809j-qcom-sysmon-abi-rebuilt/inputs.json").read_text())
    owner_maps = {}
    for name, filename in (("qcom_glink", "qcom-glink-abi-owners.json"),
                           ("qcom_glink_smem", "qcom-glink-smem-abi-owners.json")):
        evidence = json.loads((ROOT / "validation" / filename).read_text())
        if evidence["stock_identity"]["sha256"] != sha(args.stock_directory / (name + ".ko")):
            raise SystemExit("Stock ownership evidence mismatch: " + name)
        owner_maps[name] = {s: v["owner"] for s, v in evidence["stock_imports_and_live_exports"].items()
                            if v["owner"] != "vmlinux"}
    for name in ("rproc_qcom_common", "qcom_sysmon"):
        owner_maps[name] = {s: v["owner"] for s, v in inputs["module_imports"][name].items()}

    additions = {
        "qcom_glink": "ccflags-y += -I$(src)/include -I$(src) -I$(srctree) -I$(srctree)/drivers/rpmsg -DCONFIG_IPC_LOGGING=1 -DCONFIG_RPMSG_QCOM_GLINK=1\n",
        "qcom_glink_smem": "",
        "rproc_qcom_common": "ccflags-y += -I$(src)/include -I$(src) -I$(srctree) -I$(srctree)/drivers/remoteproc -DCONFIG_RPROC_SSR_NOTIF_TIMEOUT=10000 -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_RPMSG_QCOM_GLINK=1 -DCONFIG_RPMSG_QCOM_GLINK_SMEM=1 -DCONFIG_RPMSG_QCOM_SMD=1\n",
        "qcom_sysmon": "ccflags-y += -DCONFIG_QCOM_SYSMON=1 -DCONFIG_RPROC_SYSMON_NOTIF_TIMEOUT=10000 -DCONFIG_RPROC_SYSMON_SHUTDOWN_NOTIF_TIMEOUT=10000\n",
    }
    for name in NAMES:
        ref = ROOT / "references" / OWNERS[name]
        if ref.exists():
            raise SystemExit("Reference already exists: " + str(ref))
        stock = args.stock_directory / (name + ".ko")
        imports, owners = versions(stock), owner_maps[name]
        if not set(owners) <= set(imports):
            raise SystemExit("Unexpected owner evidence: " + name)
        grouped = defaultdict(dict)
        for symbol, crc in imports.items():
            if symbol in owners:
                continue
            # syscalls.c is included by build_policy.c in this kernel configuration.
            if symbol == "sched_set_fifo_low":
                path = "kernel/sched/build_policy.c"
                matches = [(path, sha(kernel / path))]
            else:
                matches = symbols.get((symbol, crc)) or symbols.get((symbol, "manual"))
            if not matches:
                raise SystemExit("No pinned kernel source for " + symbol)
            path, digest = sorted(set(matches))[0]
            if sha(kernel / path) != digest:
                raise SystemExit("Kernel hash mismatch: " + path)
            grouped[path, digest][symbol] = crc
        ref.mkdir()
        source_dir = ROOT / "candidates/strict-glink-chain" / name
        source_dir.mkdir(parents=True, exist_ok=True)
        original_dir = ROOT / "drivers" / name
        makefile = source_dir / "Makefile"
        makefile.write_text((original_dir / "Makefile").read_text() + additions[name])
        sources = []
        for file in sorted(original_dir.rglob("*")):
            if not file.is_file():
                continue
            target = str(file.relative_to(original_dir))
            path = makefile if target == "Makefile" else file
            sources.append({"path": str(path.relative_to(ROOT)), "target": target, "sha256": sha(path)})
        forced = []
        if name == "rproc_qcom_common":
            forced = ["include/linux/remoteproc/qcom_rproc.h", "include/linux/rpmsg/qcom_glink.h",
                      "include/linux/rpmsg/qcom_smd.h"]
        if name == "qcom_sysmon":
            header = ROOT / "drivers/qmi-helpers/qmi-target.h"
            sources.append({"path": str(header.relative_to(ROOT)), "target": "qmi-target.h", "sha256": sha(header)})
            forced = ["qmi-target.h"]
        functions, data = [], []
        exports = subprocess.check_output(["modprobe", "--show-exports", str(stock)], text=True)
        with stock.open("rb") as stream:
            table = ELFFile(stream).get_section_by_name(".symtab")
            for line in exports.splitlines():
                _, symbol = line.split()
                matches = table.get_symbol_by_name(symbol)
                if not matches or len(matches) != 1:
                    raise SystemExit("Invalid export: " + symbol)
                (data if matches[0]["st_info"]["type"] == "STT_OBJECT" else functions).append(symbol)
        config = {"stock_sha256": sha(stock), "macro_prefix": "../soc-repo/drivers/" +
                  ("rpmsg" if name.startswith("qcom_glink") else "remoteproc"),
                  "extra_imports": [], "kcfi_symbols": sorted(functions), "data_exports": sorted(data),
                  "report_exports": True, "verify_dependencies": True, "require_source_match": True,
                  "required_clang_build": "12833971", "provider_symbols": owners,
                  "source_providers": [{"module": o, "reference": OWNERS[o]} for o in sorted(set(owners.values()))],
                  "module_include_dirs": ["."] + (["include"] if (original_dir / "include").exists() else []),
                  "module_forced_includes": forced, "scope": "Pinned local sources and source-generated CRCs. Offline only."}
        if name == "qcom_glink":
            config["included_kernel_sources"] = [{
                "kernel_path": "kernel/sched/syscalls.c",
                "included_by": "kernel/sched/build_policy.c",
                "sha256": sha(kernel / "kernel/sched/syscalls.c")}]
        write(ref / "diagnostic.json", config)
        write(ref / "sources.json", sources)
        write(ref / "kernel-providers.json", [
            {"kernel_path": path, "sha256": digest, "build_target": str(Path(path).with_suffix(".o")),
             "symbols": entries} for (path, digest), entries in sorted(grouped.items())])
        write(ref / "evidence.json", [{"stock_module": stock.name, "stock_sha256": sha(stock),
                                       "ownership_evidence": "validation/qcom-glink-abi-owners.json" if name == "qcom_glink"
                                       else "validation/qcom-glink-smem-abi-owners.json" if name == "qcom_glink_smem"
                                       else "references/nx809j-qcom-sysmon-abi-rebuilt/inputs.json",
                                       "source_manifest": "references/nx809j-" + {
                                           "qcom_glink": "qcom-glink", "qcom_glink_smem": "qcom-glink-smem",
                                           "rproc_qcom_common": "rproc-qcom-common",
                                           "qcom_sysmon": "qcom-sysmon"}[name] + "/sources.json"}])
        print(name, len(sources), len(imports), len(functions), len(data))


if __name__ == "__main__":
    main()
