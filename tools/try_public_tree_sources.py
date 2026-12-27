#!/usr/bin/env python3
"""Compile pinned public filename leads locally. This never accesses a device."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("matches", "kernel-source", "kernel-out", "symvers", "stock-dir", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--repo", required=True)
    p.add_argument("--python", default=sys.executable)
    p.add_argument("--jobs", type=int, default=1)
    a = p.parse_args()
    a.output = a.output.resolve()
    a.output.mkdir(parents=True, exist_ok=False)
    rows = [x for x in json.loads(a.matches.read_text())
            if x["repository"] == a.repo and x["state"] == "unmapped"]
    rows.sort(key=lambda x: (a.stock_dir.joinpath(x["module"]).stat().st_size, x["module"]))

    def run(row):
        name = row["module"].removesuffix(".ko")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            raise ValueError("Invalid module name")
        dest = a.output / name
        dest.mkdir()
        module, include = dest / "module", dest / "include"
        module.mkdir()
        include.mkdir()
        rev = row["revision"]

        def fetch(path):
            if not re.fullmatch(r"[A-Za-z0-9_./-]+", path) or ".." in Path(path).parts:
                return None
            try:
                with urllib.request.urlopen(
                    f"https://raw.githubusercontent.com/{a.repo}/{rev}/{path}", timeout=20
                ) as response:
                    return response.read()
            except (OSError, urllib.error.URLError):
                return None

        data = fetch(row["path"])
        if data is None:
            return {**row, "status": "fetch_failed"}
        blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if blob != row["git_blob"]:
            raise ValueError("Git blob mismatch")
        src = module / Path(row["path"]).name
        src.write_bytes(data)
        (module / "Makefile").write_text(
            f"obj-m += {name}.o\n" +
            (f"{name}-y := {src.stem}.o\n" if name != src.stem else "") +
            f"ccflags-y += -I{include} -I{module} -Wno-error=format -Wno-error=format-extra-args\n")
        stock = a.stock_dir / row["module"]
        result = subprocess.run(["modprobe", "--show-exports", str(stock)],
                                text=True, capture_output=True)
        own = {line.split()[1] for line in result.stdout.splitlines() if len(line.split()) > 1}
        symvers = dest / "providers.symvers"
        symvers.write_text("\n".join(line for line in a.symvers.read_text().splitlines()
                                     if len(line.split()) < 2 or line.split()[1] not in own) + "\n")
        cmd = ["make", "-C", str(a.kernel_source.resolve()),
               f"O={a.kernel_out.resolve()}", "ARCH=arm64", "LLVM=1",
               "KBUILD_GENDWARFKSYMS_STABLE=1", f"M={module}",
               f"KBUILD_EXTRA_SYMBOLS={symvers}", "modules"]
        headers, adapted = {}, False
        for _ in range(7):
            log = dest / "build.log"
            with log.open("w") as stream:
                rc = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT).returncode
            if not rc:
                break
            text = log.read_text()
            fetched = False
            for inc in re.findall(r"fatal error: '([^']+)' file not found", text):
                for remote, local in ((f"include/{inc}", include / inc),
                                      (str(Path(row["path"]).parent / inc), module / inc)):
                    if ".." in Path(inc).parts or Path(inc).is_absolute() or local.exists():
                        continue
                    body = fetch(remote)
                    if body is not None:
                        local.parent.mkdir(parents=True, exist_ok=True)
                        local.write_bytes(body)
                        headers[remote] = hashlib.sha256(body).hexdigest()
                        fetched = True
                        break
            if fetched:
                continue
            if not adapted and "incompatible function pointer types initializing 'void (*)(struct platform_device *)'" in text:
                code = src.read_text()
                match = re.search(r"\.remove\s*=\s*(\w+)", code)
                if match:
                    fn = match.group(1)
                    z = re.search(r"static int " + re.escape(fn) +
                                  r"\(struct platform_device \*\w+\)\s*\{", code)
                    if z:
                        start = code.index("{", z.start())
                        depth, end = 1, start + 1
                        while depth and end < len(code):
                            depth += (code[end] == "{") - (code[end] == "}")
                            end += 1
                        body = code[start:end]
                        returns = re.findall(r"\breturn\s+([^;]+);", body)
                        if returns and all(v.strip() == "0" for v in returns):
                            body = re.sub(r"\breturn\s+0;", "return;", body)
                            code = code[:start] + body + code[end:]
                            code = code[:z.start()] + code[z.start():].replace(
                                "static int " + fn, "static void " + fn, 1)
                            src.write_text(code)
                            adapted = True
                            continue
            break
        out = {**row, "source_url": f"https://github.com/{a.repo}/blob/{rev}/{row['path']}",
               "source_sha256": hashlib.sha256(data).hexdigest(), "headers": headers,
               "adapted_remove": adapted, "status": "build_failed" if rc else "built"}
        if rc:
            out["errors"] = [re.sub(r"^.*?: (?:fatal )?error:", "error:", line).strip()[:220]
                             for line in log.read_text().splitlines() if "error:" in line][:3]
        else:
            report = dest / "functions.json"
            with report.open("w") as stream:
                subprocess.run([a.python, str(ROOT / "tools/compare_ledtrig_functions.py"),
                                "--stock", str(stock), "--candidate", str(module / (name + ".ko"))],
                               stdout=stream, check=True)
            functions = json.loads(report.read_text()).values()
            out.update(stock_functions=sum(bool(v["stock"]) for v in functions),
                       candidate_functions=sum(bool(v["candidate"]) for v in functions),
                       matching_functions=sum(bool(v["stock"] and v["candidate"] and
                           v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]) for v in functions))
        return out

    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        results = list(pool.map(run, rows))
    (a.output / "results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
