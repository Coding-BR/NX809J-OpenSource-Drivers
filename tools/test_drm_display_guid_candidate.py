#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Exercise the candidate GUID helper with a deterministic host random stub."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "variants/nx809j-drm-display-helper-mixed/drm_dp_mst_topology.c"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    match = re.search(r"^static bool drm_dp_validate_guid\([^;]*?\)\s*\{.*?^\}",
                      SOURCE.read_text(), re.M | re.S)
    if not match:
        raise SystemExit("GUID helper missing")
    prefix = r"""
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <string.h>
typedef struct { unsigned char b[16]; } guid_t;
struct drm_dp_mst_topology_mgr { int unused; };
static unsigned int calls, seed;
static bool guid_is_null(const guid_t *g) {
    const guid_t zero = {0};
    return !memcmp(g, &zero, sizeof(zero));
}
static void get_random_bytes(void *out, size_t n) {
    unsigned char *p = out;
    assert(n == 16);
    calls++;
    for (size_t i = 0; i < n; i++) p[i] = (unsigned char)(seed + i);
}
"""
    suffix = r"""
int main(void) {
    struct drm_dp_mst_topology_mgr mgr = {0};
    for (seed = 0; seed < 256; seed++) {
        guid_t g = {0}, expected;
        unsigned int before = calls;
        assert(!drm_dp_validate_guid(&mgr, &g));
        for (size_t i = 0; i < sizeof(expected.b); i++)
            expected.b[i] = (unsigned char)(seed + i);
        expected.b[8] = (expected.b[8] & 0x3f) | 0x80;
        expected.b[7] = (expected.b[7] & 0x0f) | 0x40;
        assert(!memcmp(&g, &expected, sizeof(g)) && calls == before + 1);
        assert(drm_dp_validate_guid(&mgr, &g));
        assert(!memcmp(&g, &expected, sizeof(g)) && calls == before + 1);
    }
    return 0;
}
"""
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "test.c"
        binary = Path(tmp) / "test"
        source.write_text(prefix + match.group() + suffix)
        subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                        "-Wno-unused-parameter", str(source), "-o", str(binary)], check=True)
        subprocess.run([str(binary)], check=True)
    result = {"state": "host_simulation_pass", "cases": 512,
              "scope": "GUID generation and preservation only; no kernel or hardware test."}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
