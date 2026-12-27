#!/usr/bin/env python3
"""Add project metadata to pinned Linux PON and SMD source files."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "qcom_pon": ("qcom-pon.c", "2f8297c387dc12aa9eba0d55968f72b69775e3aad8930f5cacacf71f387b26a6", "qcom-pon"),
    "qcom_smd": ("qcom_smd.c", "55fca0bc5dd1f316103e76b9f188702026869f8a689cc07ec2755d91d07b2ef0", "qcom-smd"),
}
for directory, (filename, expected, version) in FILES.items():
    source = ROOT / "references" / ("linux-" + version) / filename
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit(f"Unexpected source hash: {source}")
    output = ROOT / "drivers" / directory / filename
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data + (f'\nMODULE_AUTHOR("Coding-BR");\nMODULE_VERSION("coding-br-{version}-1");\n').encode())
