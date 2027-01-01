#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Reproduce the historical tree's ARM64 GKI protected-module name rule."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references/nx809j-gki-protected-list-source.json"
LISTS = ("_COMMON_GKI_MODULES_LIST", "_ARM64_GKI_MODULES_LIST",
         "_KUNIT_FRAMEWORK_MODULES", "_KUNIT_COMMON_MODULES_LIST",
         "_KUNIT_CLK_MODULES_LIST", "_COMMON_UNPROTECTED_MODULES_LIST")


def generate(text):
    values = {}
    for node in ast.parse(text).body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name) and node.targets[0].id in LISTS):
            name = node.targets[0].id
            if name in values:
                raise ValueError("Duplicate list: " + name)
            values[name] = ast.literal_eval(node.value)
    if set(values) != set(LISTS):
        raise ValueError("Missing module lists")
    all_modules = sum((values[name] for name in LISTS[:-1]), [])
    excluded = values[LISTS[-1]]
    for name in all_modules + excluded:
        path = Path(name)
        if path.is_absolute() or ".." in path.parts or not name.endswith(".ko"):
            raise ValueError("Invalid module path: " + name)
    # BUILD.bazel removes .ko from the sorted get_gki_protected_modules_list result.
    return [name.removesuffix(".ko") for name in sorted(
        name for name in all_modules if name not in excluded)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="New file in a build output tree")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text())
    for name, expected in manifest["files"].items():
        if hashlib.sha256((args.kernel_source / name).read_bytes()).hexdigest() != expected["sha256"]:
            raise SystemExit("Source hash mismatch: " + name)
    names = generate((args.kernel_source / "modules.bzl").read_text())
    data = ("\n".join(names) + "\n").encode()
    with args.output.open("xb") as output:
        output.write(data)
    print(json.dumps(dict(names=len(names), sha256=hashlib.sha256(data).hexdigest(),
                          scope="Historical source rule; device build provenance remains unverified."), indent=2))


if __name__ == "__main__":
    main()
