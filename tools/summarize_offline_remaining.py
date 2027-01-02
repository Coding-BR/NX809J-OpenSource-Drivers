#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize the local offline inventory without querying the phone."""
from collections import Counter
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "inventory/offline-progress.csv").open(newline="") as stream:
    rows = list(csv.DictReader(stream))
if len({r["sha256"] for r in rows}) != len(rows):
    raise SystemExit("Duplicate original module hashes")
lines = [
    "# Pendências offline / Offline remaining", "",
    "Gerado de [offline-progress.csv](offline-progress.csv). Cada hash original é contado uma vez. "
    "A categoria de CRC de fontes exige runtime normalizado e provedores classificados como fontes. "
    "A categoria source_linked_crc_mismatch registra funções e runtime coincidentes com CRC direto divergente. "
    "O índice inclui relatórios históricos com critérios diferentes. / "
    "The source-CRC category requires normalized runtime and source-classified providers. "
    "Historical reports use different criteria. The source-linked CRC mismatch category records "
    "matching function bodies and normalized runtime with a differing direct import or export CRC.", "",
    "| Inventário / Inventory | Total | CRC de fontes / Source CRC | "
    "Sem essa classificação / Outside that classification |",
    "|---|---:|---:|---:|",
]
for origin in ("vendor_dlkm", "vendor_boot_only", "total"):
    group = rows if origin == "total" else [r for r in rows if r["inventory"] == origin]
    matched = sum(r["offline_report_state"] == "offline_match_source_crc" for r in group)
    lines.append(f"| {origin} | {len(group)} | {matched} | {len(group) - matched} |")
lines += ["", "## Distribuição / Breakdown", "", "| Estado / State | Quantidade / Count |", "|---|---:|"]
for state, count in sorted(Counter(r["offline_report_state"] for r in rows).items()):
    lines.append(f"| `{state}` | {count} |")
lines += ["", "A classificação offline não comprova funcionamento físico nem equivalência integral. "
          "Os 416 arquivos cobrem módulos de vendor_dlkm e exclusivos de vendor_boot, "
          "com duplicatas idênticas removidas. Não incluem código embutido no kernel. / "
          "Offline classification does not prove physical operation or full equivalence. "
          "Built-in kernel code is outside this inventory.", ""]
target = ROOT / "inventory/offline-remaining.md"
target.write_text("\n".join(lines))
print(target.read_text())
