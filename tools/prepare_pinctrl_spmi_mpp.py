#!/usr/bin/env python3
"""Reproduce the scoped NX809J MPP table adaptation from the pinned Linux file."""
import argparse
import hashlib
from pathlib import Path

SOURCE_SHA256 = "96efcadb00525d4838364dedce6a64d0c5970d6863f8cf8e2469b6193604c2fd"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise SystemExit("Unexpected source hash")
    text = raw.decode()
    entry = '\t{ .compatible = "qcom,pm8937-mpp", .data = (void *) 4 },\n'
    if text.count(entry) != 1:
        raise SystemExit("Unexpected compatibility table")
    text = text.replace(entry, "")
    text += '\nMODULE_AUTHOR("Coding-BR");\nMODULE_VERSION("coding-br-pinctrl-spmi-mpp-1");\n'
    args.output.write_text(text)


if __name__ == "__main__":
    main()
