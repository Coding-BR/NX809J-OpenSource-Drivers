# Pendências offline / Offline remaining

Gerado de [offline-progress.csv](offline-progress.csv). Cada hash original é contado uma vez. A categoria de CRC de fontes exige runtime normalizado e provedores classificados como fontes. A categoria source_linked_crc_mismatch registra funções e runtime coincidentes com CRC direto divergente. O índice inclui relatórios históricos com critérios diferentes. / The source-CRC category requires normalized runtime and source-classified providers. Historical reports use different criteria. The source-linked CRC mismatch category records matching function bodies and normalized runtime with a differing direct import or export CRC.

| Inventário / Inventory | Total | CRC de fontes / Source CRC | Sem essa classificação / Outside that classification |
|---|---:|---:|---:|
| vendor_dlkm | 305 | 172 | 133 |
| vendor_boot_only | 111 | 100 | 11 |
| total | 416 | 272 | 144 |

## Distribuição / Breakdown

| Estado / State | Quantidade / Count |
|---|---:|
| `legacy_normalized_report` | 15 |
| `legacy_strict_report` | 30 |
| `no_indexed_candidate` | 4 |
| `offline_match_source_crc` | 272 |
| `offline_match_with_partial_provider` | 29 |
| `partial_report` | 59 |
| `source_linked_crc_mismatch` | 7 |

A classificação offline não comprova funcionamento físico nem equivalência integral. Os 416 arquivos cobrem módulos de vendor_dlkm e exclusivos de vendor_boot, com duplicatas idênticas removidas. Não incluem código embutido no kernel. / Offline classification does not prove physical operation or full equivalence. Built-in kernel code is outside this inventory.
