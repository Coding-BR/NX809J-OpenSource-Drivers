#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Run selected unmodified candidate C functions against host-side fixtures."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

FUNCTIONS = {"cfg.c": ("ieee80211_set_tx_power", "ieee80211_get_tx_power",
                       "ieee80211_del_intf_link"),
             "rate.c": ("ieee80211_check_rate_mask",)}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def extract(source, name):
    # Mask comments and string literals while retaining all original offsets.
    pattern = r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
    masked = re.sub(pattern, lambda m: " " * len(m.group()), source)
    matches = list(re.finditer(r"(?m)^(?:static\s+)?(?:int|void)\s+" +
                               re.escape(name) + r"\s*\(", masked))
    if len(matches) != 1:
        raise ValueError(f"Expected one definition of {name}")
    start = matches[0].start()
    opening = masked.find("{", matches[0].end())
    if opening < 0 or ";" in masked[matches[0].end():opening]:
        raise ValueError(f"Missing function body for {name}")
    depth = 0
    for pos in range(opening, len(masked)):
        if masked[pos] == "{":
            depth += 1
        elif masked[pos] == "}":
            depth -= 1
            if not depth:
                return source[start:pos + 1]
    raise ValueError(f"Unclosed function {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True,
                        help="Prepared candidate net/mac80211 directory")
    parser.add_argument("--cc", default="cc")
    args = parser.parse_args()
    harness = Path(__file__).resolve().parents[1] / "tests/mac80211_callbacks_harness.c"
    bodies, hashes = [], {}
    for filename, names in FUNCTIONS.items():
        raw = (args.source_dir / filename).read_bytes()
        hashes[filename] = digest(raw)
        for name in names:
            bodies.append(extract(raw.decode(), name))
    with tempfile.TemporaryDirectory(prefix="nx809j-mac80211-test-") as tmp:
        directory = Path(tmp)
        (directory / "nx_mac_functions.inc").write_text("\n\n".join(bodies) + "\n")
        binary = directory / "test"
        subprocess.run([args.cc, "-std=c11", "-O1", "-g", "-fsanitize=undefined",
                        "-fno-sanitize-recover=all", "-I", str(directory), str(harness),
                        "-o", str(binary)], check=True)
        run = subprocess.run([str(binary)], capture_output=True, text=True)
        if run.returncode:
            raise RuntimeError(f"Callback test failed ({run.returncode})\n{run.stdout}{run.stderr}")
    print(json.dumps({"scope": "Selected candidate C functions with host-side synthetic kernel "
                     "services. No kernel, firmware, radio or device runtime validation.",
                      "source_sha256": hashes, "functions": [n for ns in FUNCTIONS.values() for n in ns],
                      "compiler": subprocess.check_output([args.cc, "--version"], text=True).splitlines()[0],
                      "undefined_behavior_sanitizer": True,
                      "passed": run.stdout.splitlines()}, indent=2))


if __name__ == "__main__":
    main()
