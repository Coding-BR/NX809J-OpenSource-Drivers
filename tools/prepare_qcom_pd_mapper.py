#!/usr/bin/env python3
"""Reproduce the offline platform-table adaptation from the pinned Linux source."""
import argparse
import hashlib
from pathlib import Path
import re

SOURCE_SHA256 = "097b468aab7478e95eba3a469d038cfe67fb1fc71cadce8cee4a27eed274976a"
REMOVED = ("apq8016", "msm8909", "msm8916", "msm8939", "qcm6490", "sm7325", "x1e80100")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    raw = args.source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise SystemExit("Unexpected source hash")
    source, count = re.subn(
        r"static const struct qcom_pdm_domain_data \*x1e80100_domains\[\] = \{.*?\n\};\n\n",
        "", raw.decode(), flags=re.S)
    if count != 1:
        raise SystemExit("Unexpected x1e80100 domain table")
    lines = source.splitlines(keepends=True)
    selected = [line for line in lines if any(f'.compatible = "qcom,{n}"' in line for n in REMOVED)]
    if len(selected) != len(REMOVED):
        raise SystemExit("Unexpected compatible table")
    source = "".join(line for line in lines if line not in selected)
    source += '\nMODULE_AUTHOR("Coding-BR");\nMODULE_VERSION("coding-br-qcom-pd-mapper-offline-1");\n'
    args.output.write_text(source)

if __name__ == "__main__":
    main()
