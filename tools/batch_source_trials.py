#!/usr/bin/env python3
"""Build local source leads for comparison. Never accesses or modifies a device."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess


def output(command):
    return subprocess.run(command, text=True, capture_output=True, check=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for option in ("plan", "index", "common", "vendor", "kernel-out", "symvers", "stock",
                   "python", "tools", "output"):
        p.add_argument("--" + option, type=Path, required=True)
    p.add_argument("--build", action="store_true", help="Run builds. Without this flag, list the plan.")
    p.add_argument("--cflag", action="append", default=[], help="Additional compiler flag, recorded in the result")
    a = p.parse_args()
    plan = json.loads(a.plan.read_text())
    index = json.loads(a.index.read_text())["files"]
    if not a.build:
        print(f"{len(plan)} source leads. Add --build to compile locally.")
        return
    a.output.mkdir(parents=True, exist_ok=True)
    results = []
    base = a.symvers.read_text().splitlines()
    for row in plan:
        name, label, rel, config = (row[k] for k in ("module", "root", "source", "config"))
        if not re.fullmatch(r"[\w.-]+", name) or not re.fullmatch(r"CONFIG_\w+", config):
            raise ValueError("Invalid module or configuration")
        root = getattr(a, label).resolve()
        if Path(rel).is_absolute() or ".." in Path(rel).parts:
            raise ValueError("Source must be relative to its root")
        source = root / rel
        data = source.read_bytes()
        sid = label + "/" + rel
        if hashlib.sha256(data).hexdigest() != index[sid]["sha256"]:
            raise ValueError(f"Source changed since indexing: {sid}")
        dest = a.output / name
        if dest.exists():
            raise FileExistsError(dest)
        module = dest / "module"
        module.mkdir(parents=True)
        (module / source.name).write_bytes(data + (
            f'\nMODULE_AUTHOR("Coding-BR");\nMODULE_VERSION("coding-br-{name}-review");\n'
        ).encode())
        if source.stem == name:
            make = f"obj-m += {name}.o\n"
        else:
            make = f"obj-m += {name}.o\n{name}-y := {source.stem}.o\n"
        includes = [source.parent]
        if label == "vendor":
            parts = Path(rel).parts
            if len(parts) < 4 or parts[:2] != ("qcom", "opensource"):
                raise ValueError(f"Unexpected vendor path {rel}")
            vendor_tree = root.joinpath(*parts[:3])
            includes += [vendor_tree / "include", vendor_tree / "include/uapi"]
        make += "ccflags-y += " + " ".join(shlex.quote("-I" + str(x)) for x in includes) + "\n"
        (module / "Makefile").write_text(make)
        stock = (a.stock / (name + ".ko")).resolve()
        if not stock.is_file():
            raise FileNotFoundError(stock)
        exports = output(["modprobe", "--show-exports", str(stock)])
        own = {line.split()[1] for line in exports.stdout.splitlines() if len(line.split()) >= 2}
        providers = dest / "providers.symvers"
        providers.write_text("\n".join(line for line in base
            if len(line.split()) < 2 or line.split()[1] not in own) + "\n")
        prefix = ("../soc-repo/" if label == "common" else "../vendor/") + str(Path(rel).parent)
        define = config + ("_MODULE" if label == "common" else "")
        flags = f"-fmacro-prefix-map={module.resolve()}={prefix} -D{define}=1 " + " ".join(a.cflag)
        cmd = ["make", "-s", "-C", str(a.common.resolve()), "O=" + str(a.kernel_out.resolve()),
               "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
               "M=" + str(module.resolve()), "KCFLAGS=" + flags,
               "KBUILD_EXTRA_SYMBOLS=" + str(providers.resolve()), "modules"]
        rec = dict(row, source_sha256=index[sid]["sha256"],
                   license=index[sid]["license_tag"], public_url=index[sid]["possible_public_url"],
                   additional_cflags=a.cflag)
        try:
            run = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
            (dest / "build.log").write_bytes(run.stdout)
            rec["status"] = "built" if run.returncode == 0 else "failed"
        except subprocess.TimeoutExpired:
            rec["status"] = "timeout"
        if rec["status"] == "built":
            candidate = module / (name + ".ko")
            for tool, filename, extra in [
                ("compare_ledtrig_functions.py", "functions.json", []),
                ("compare_module_runtime.py", "runtime.json", ["--codetag-lines"])]:
                r = output([str(a.python), str(a.tools / tool), "--stock", str(stock),
                            "--candidate", str(candidate), *extra])
                if r.returncode:
                    rec["status"] = "comparison_failed"
                    rec["error"] = r.stderr[-500:]
                    break
                (dest / filename).write_text(r.stdout)
            if rec["status"] == "built":
                funcs = json.loads((dest / "functions.json").read_text())
                rec["stock_functions"] = sum(x["stock"] is not None for x in funcs.values())
                rec["matching_functions"] = sum(bool(x["stock"] and x["candidate"] and
                    x["stock"]["raw_sha256"] == x["candidate"]["raw_sha256"]) for x in funcs.values())
                def versions(path):
                    return sorted(output(["modprobe", "--show-modversions", str(path)]).stdout.splitlines())
                rec["versions_match"] = versions(stock) == versions(candidate)
                rec["normalized_runtime_match"] = json.loads((dest / "runtime.json").read_text())["object_normalized_match"]
        results.append(rec)
        (a.output / "results.json").write_text(json.dumps(results, indent=2) + "\n")
        print(name, rec["status"], rec.get("matching_functions", ""), "/", rec.get("stock_functions", ""),
              "versions", rec.get("versions_match", ""), flush=True)


if __name__ == "__main__":
    main()
