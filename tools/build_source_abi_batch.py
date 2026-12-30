#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build strict source-ABI candidates in dependency order using a session cache."""
import argparse
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-directory", "test-python", "cache"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("modules", nargs="+")
    args = parser.parse_args()
    if args.jobs < 1:
        raise SystemExit("jobs must be positive")
    cache = args.cache.resolve()
    if args.resume:
        certs = list(cache.glob("*/cache-certificate.json"))
        sessions = {json.loads(p.read_text())["session"] for p in certs}
        if len(sessions) != 1:
            raise SystemExit("Resume requires exactly one existing cache session")
        session = sessions.pop()
    else:
        cache.mkdir(parents=True, exist_ok=False)
        session = str(uuid.uuid4())
    # Hold the lock until the batch exits. Concurrent writers share output paths.
    lock = (cache / ".batch.lock").open("a")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit("Another batch is using this cache") from None
    env = os.environ.copy()
    env["NX809J_PROVIDER_CACHE_SESSION"] = session
    from build_source_diagnostic import cache_fingerprint, sha
    compiler = subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]
    graph = {}

    def visit(name, reference=None, stack=()):
        if not re.fullmatch(r"[a-z0-9_][a-z0-9_-]*", name):
            raise ValueError("Invalid module: " + name)
        reference = reference or "nx809j-" + name.replace("_", "-") + "-source-abi"
        if name in stack:
            raise ValueError("Dependency cycle: " + " -> ".join((*stack, name)))
        if name in graph:
            return
        config = json.loads((ROOT / "references" / reference / "diagnostic.json").read_text())
        if not config.get("require_source_match") or any(config.get(k) for k in (
                "source_provider", "type_provider", "boot_source_providers")):
            raise ValueError("Unsupported strict configuration: " + name)
        deps = {item["module"] for item in config.get("source_providers", [])}
        for item in config.get("source_providers", []):
            visit(item["module"], item["reference"], (*stack, name))
        graph[name] = (reference, deps)

    for name in args.modules:
        visit(name)
    log_dir = cache / ("batch-logs-" + str(time.time_ns()))
    log_dir.mkdir()

    def build(name):
        reference, _ = graph[name]
        out = cache / name
        cert = out / "cache-certificate.json"
        if cert.exists():
            data = json.loads(cert.read_text())
            expected = cache_fingerprint(reference, args.stock_directory.resolve() / (name + ".ko"),
                                        args.kernel_source.resolve(), args.kernel_out.resolve(), compiler)
            if (data["session"] != session or data["fingerprint"] != expected
                    or data["report_sha256"] != sha(out / "report.json")
                    or data["candidate_sha256"] != sha(out / "module" / (name + ".ko"))
                    or json.loads((out / "report.json").read_text())["state"] != "offline_source_match"):
                raise ValueError("Invalid cached build: " + name)
            return True
        if out.exists():
            out.rename(cache / ("interrupted-" + name + "-" + str(time.time_ns())))
        command = [str(args.test_python), str(ROOT / "tools/build_source_diagnostic.py"),
                   "--module", name, "--reference", reference,
                   "--kernel-source", str(args.kernel_source.resolve()),
                   "--kernel-out", str(args.kernel_out.resolve()),
                   "--stock", str(args.stock_directory.resolve() / (name + ".ko")),
                   "--test-python", str(args.test_python.absolute()),
                   "--output", str(out), "--provider-directory", str(args.stock_directory.resolve()),
                   "--provider-cache", str(cache)]
        with (log_dir / (name + ".log")).open("w") as log:
            return subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT).returncode == 0

    pending, running, passed, failed = set(graph), {}, set(), set()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        while pending or running:
            for name in sorted(pending.copy()):
                deps = graph[name][1]
                if deps & failed:
                    pending.remove(name)
                    failed.add(name)
                    print("SKIPPED", name, flush=True)
                elif deps <= passed and len(running) < args.jobs:
                    pending.remove(name)
                    running[pool.submit(build, name)] = name
                    print("BUILD", name, flush=True)
            if not running:
                if pending:
                    if any(graph[name][1] & failed for name in pending):
                        continue
                    raise RuntimeError("Unresolved dependency graph")
                break
            done, _ = wait(running, return_when=FIRST_COMPLETED)
            for future in done:
                name = running.pop(future)
                try:
                    ok = future.result()
                except Exception as exc:
                    print("ERROR", name, str(exc), flush=True)
                    ok = False
                (passed if ok else failed).add(name)
                print("PASS" if ok else "FAIL", name, flush=True)
    print(f"{len(passed)} passed, {len(failed)} failed or skipped", flush=True)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
