#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Test a bounded set of parameter names against the compiler's PMIC type graph."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zlib

FIRST = ("dev device pdev parent parent_dev devp dev_ptr client_dev client_device dev_data "
         "dev_node device_ptr parent_device pdev_dev dev_parent dev1 p_dev dev_in dev_arg dev_client").split()
SECOND = ("client_data data pdata cdata cl_data client client_info client_params client_cfg "
          "client_config client_desc client_desc_data info config params cd cldata dev_data client_pdata "
          "pmic_data pmic_client_data pmic_glink_client_data glink_data glink_client_data client_args "
          "client_arg client_details client_info_data data_in in_data ddata c_data client_reg_data cl_data").split()
SYMBOL = "pmic_glink_register_client"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("generator", "object", "stock", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    generated = subprocess.run([str(a.generator), "-s", "--dump-versions", str(a.object)],
                               input=SYMBOL + "\n", text=True, capture_output=True, check=True)
    match = re.fullmatch(r"#SYMVER " + SYMBOL + r" (0x[0-9a-f]+)\s*", generated.stdout)
    lines = [line.split(" ", 1)[1] for line in generated.stderr.splitlines()
             if line.startswith(SYMBOL + " ")]
    if not match or len(lines) != 1:
        raise ValueError("Unexpected compiler output")
    graph = lines[0]
    source_crc = int(match[1], 16)
    if zlib.crc32(graph.encode()) != source_crc:
        raise ValueError("Compiler CRC calibration failed")
    exports = subprocess.check_output(["modprobe", "--show-exports", str(a.stock)], text=True)
    target = next(int(crc, 16) for crc, name, *_ in
                  (line.split() for line in exports.splitlines()) if name == SYMBOL)
    a_sep, b_sep = " dev , formal_parameter ", " client_data ) -> "
    if graph.count(a_sep) != 1 or graph.count(b_sep) != 1:
        raise ValueError("Unexpected parameter graph")
    prefix, rest = graph.split(a_sep)
    middle, suffix = rest.split(b_sep)
    matches = []
    for first in FIRST:
        crc = zlib.crc32((prefix + " " + first + " , formal_parameter " + middle + " ").encode())
        for second in SECOND:
            if zlib.crc32((second + " ) -> " + suffix).encode(), crc) == target:
                matches.append({"first": first, "second": second})
    result = {"stock_sha256": sha(a.stock), "object_sha256": sha(a.object),
              "graph_sha256": hashlib.sha256(graph.encode()).hexdigest(),
              "source_crc": hex(source_crc), "stock_crc": hex(target),
              "first_names": FIRST, "second_names": SECOND, "tested": len(FIRST) * len(SECOND),
              "matches": matches,
              "scope": "Parameter names only, with the compiled type graph unchanged. Any match needs a source-level compiler confirmation."}
    a.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
