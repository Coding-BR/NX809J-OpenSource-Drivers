#!/usr/bin/env python3
"""Find filename leads in pinned public GitHub kernel driver trees."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import re
import urllib.request

TREES = {
    "Crisp-los/android_kernel_xiaomi_sm8750": "e3790eee85fb8ebee9df53b6fe198980b5a76467",
    "Peridot-Development/kernel_xiaomi_peridot": "062233df735dd3db2e20aea2f7d3f87c0b1ffde2",
}


def variants(name):
    key = re.sub(r"[^a-z0-9]", "", name.lower().removesuffix(".ko").removesuffix(".c"))
    return {key, *(key[len(p):] for p in ("qcom", "qti", "msm") if key.startswith(p))}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "NX809J-source-research",
                                               "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.inventory.open(newline="") as stream:
        modules = [r for r in csv.DictReader(stream)
                   if r["state"] not in ("offline_match", "device_coding_br_live")]
    lookup = defaultdict(list)
    for module in modules:
        for key in variants(module["file"]):
            lookup[key].append(module)
    matches, trees = [], []
    for repo, rev in TREES.items():
        root = get(f"https://api.github.com/repos/{repo}/git/trees/{rev}")
        sha = next(x["sha"] for x in root["tree"] if x["path"] == "drivers" and x["type"] == "tree")
        tree = get(f"https://api.github.com/repos/{repo}/git/trees/{sha}?recursive=1")
        if tree["truncated"]:
            raise RuntimeError(f"Truncated GitHub tree for {repo}")
        files = [x for x in tree["tree"] if x["type"] == "blob" and x["path"].endswith(".c")]
        trees.append({"repository": repo, "revision": rev, "tree_sha": sha,
                      "truncated": False, "c_files": len(files)})
        for entry in files:
            found = {m["file"]: m for key in variants(Path(entry["path"]).name)
                     for m in lookup.get(key, [])}
            for module in found.values():
                matches.append({"module": module["file"], "state": module["state"],
                                "repository": repo, "revision": rev,
                                "path": "drivers/" + entry["path"], "git_blob": entry["sha"]})
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "trees.json").write_text(json.dumps(trees, indent=2) + "\n")
    (args.output / "name-matches.json").write_text(json.dumps(matches, indent=2) + "\n")


if __name__ == "__main__":
    main()
