# Pendências offline / Offline remaining

Gerado de [offline-progress.csv](offline-progress.csv). Cada hash original é contado uma vez. A categoria de CRC de fontes exige runtime normalizado e provedores classificados como fontes. O índice inclui relatórios históricos com critérios diferentes. / The source-CRC category requires normalized runtime and source-classified providers. Historical reports use different criteria.

| Inventário / Inventory | Total | CRC de fontes / Source CRC | Sem essa classificação / Outside that classification |
|---|---:|---:|---:|
| vendor_dlkm | 305 | 169 | 136 |
| vendor_boot_only | 111 | 99 | 12 |
| total | 416 | 268 | 148 |

## Distribuição / Breakdown

| Estado / State | Quantidade / Count |
|---|---:|
| `legacy_normalized_report` | 21 |
| `legacy_strict_report` | 45 |
| `no_indexed_candidate` | 7 |
| `offline_match_source_crc` | 268 |
| `offline_match_with_partial_provider` | 16 |
| `offline_match_with_stock_provider` | 1 |
| `partial_report` | 58 |

A classificação offline não comprova funcionamento físico nem equivalência integral. Os 416 arquivos cobrem módulos de vendor_dlkm e exclusivos de vendor_boot, com duplicatas idênticas removidas. Não incluem código embutido no kernel. / Offline classification does not prove physical operation or full equivalence. Built-in kernel code is outside this inventory.
