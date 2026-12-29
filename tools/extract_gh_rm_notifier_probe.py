#!/usr/bin/env python3
"""Extract two unchanged provider functions for a compile-only CRC probe."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    entry = json.loads(a.manifest.read_text())
    source = (a.root / entry["local_path"]).read_bytes()
    if hashlib.sha256(source).hexdigest() != entry["sha256"]:
        raise SystemExit("Provider source hash mismatch")
    blocks = []
    for name in ("gh_rm_register_notifier", "gh_rm_unregister_notifier"):
        pattern = (r"int " + name + r"\(struct notifier_block \*nb\)\n\{[^}]+\}\n"
                   r"EXPORT_SYMBOL_GPL\(" + name + r"\);")
        match = re.search(pattern, source.decode())
        if not match:
            raise SystemExit("Missing provider function: " + name)
        blocks.append(match.group())
    a.output.write_text("#include <linux/notifier.h>\n#include <linux/export.h>\n"
                        "extern struct srcu_notifier_head gh_rm_notifier;\n"
                        + "\n".join(blocks) + "\n")


if __name__ == "__main__":
    main()
