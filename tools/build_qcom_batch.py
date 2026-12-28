#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build and compare one QCOM candidate offline. No device access."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = root / "references/nx809j-offline-qcom-batch/sources.json"
m = json.loads(manifest.read_text())
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("module", choices=m["modules"])
a = p.parse_args()
item = m["modules"][a.module]
for name in ("KERNEL_SOURCE", "KERNEL_OUT", "SYMVERS", "STOCK", "OUT", "PROVIDER_DIR"):
    if not os.environ.get(name):
        raise SystemExit("Missing environment variable: " + name)
out = Path(os.environ["OUT"]).resolve()
if out.exists():
    raise SystemExit("Output directory already exists")
stock = Path(os.environ["STOCK"]).resolve()
providers = Path(os.environ["PROVIDER_DIR"]).resolve()
def tool(name, *args, **kwargs):
    return subprocess.run([sys.executable, str(root / "tools" / name), *map(str, args)],
                          check=True, **kwargs)
tool("verify_qcom_batch_sources.py", "--module", a.module)
out.mkdir(parents=True)
shutil.copytree(root / item["driver"], out / "module")
optional = ["--allow-absent-own"] if os.environ.get("ALLOW_ABSENT_OWN_EXPORT") == "1" else []
tool("prepare_qcom_batch_symvers.py", *optional, "--symbols", os.environ["SYMVERS"],
     "--stock", stock, "--provider-dir", providers, "--output", out / "current.symvers",
     "--manifest", manifest, "--module", a.module)
prefix = str(out / "module")
cmd = ["make", "-C", os.environ["KERNEL_SOURCE"], "O=" + os.environ["KERNEL_OUT"],
       "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1", "MODULE=" + a.module,
       "M=" + prefix, "DEFINES=" + " ".join(item["defines"]),
       "CORESIGHT_PREINCLUDE=" + str(int(item["coresight_preinclude"])),
       "KCFLAGS=-fmacro-prefix-map=" + prefix + "=../soc-repo/" + item["source_dir"] +
       " -fdebug-prefix-map=" + prefix + "=../soc-repo/" + item["source_dir"],
       "KBUILD_EXTRA_SYMBOLS=" + str(out / "current.symvers"), "modules"]
with (out / "build.log").open("w") as log:
    subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
args = []
for provider in item["providers"]:
    args.extend(["--provider", providers / (provider + ".ko")])
with (out / "audit.json").open("w") as report:
    tool("audit_qcom_batch.py", "--module", a.module, "--stock", stock,
         "--candidate", out / "module" / (a.module + ".ko"), *args, stdout=report)
print("Offline comparison passed:", out / "audit.json")
