#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the pinned, unmodified GPL source used as the reconstruction base."""
import hashlib
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / "references/nx809j-pm8941-pwrkey/pm8941-pwrkey-common.c").read_bytes()
assert hashlib.sha256(source).hexdigest() == "a6294dcb20e933aa7d8f2a878283111e5ac9b592575e393455d4ed624655df20"
assert hashlib.sha1(b"blob " + str(len(source)).encode() + b"\0" + source).hexdigest() == "bab710023d8f1c2bbd04ca02d1571fddafc89006"
print("Pinned PM8941 source verified.")
