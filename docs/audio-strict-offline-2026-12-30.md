# Áudio · comparação estrita offline / Audio offline comparison

Oito módulos foram compilados com fontes fixadas e CRCs gerados das fontes do kernel e dos provedores. Os relatórios verificam funções, exportações, importações, KCFI, dependências e seções normalizadas. Nenhum candidato foi assinado ou instalado nesta rodada. A comparação não comprova funcionamento físico.

Eight modules were built using pinned sources and source-generated kernel and provider CRCs. Reports check functions, exports, imports, KCFI, dependencies and normalized sections. No candidate was signed or installed in this round. Hardware operation remains unverified.

| Módulo | Funções | CRCs kernel + módulos | Exportações | Evidências |
|---|---:|---:|---:|---|
| smartpa_stat_dlkm | 6/6 | 9 + 0 | 2 | [Relatório](../validation/smartpa-stat-dlkm-strict-upgrade-candidate.json) · [Fontes e origem](../references/nx809j-smartpa-stat-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/smartpa-stat-dlkm/) |
| aw882xx_dlkm | 294/294 | 75 + 2 | 0 | [Relatório](../validation/aw882xx-dlkm-strict-upgrade-candidate.json) · [Fontes e origem](../references/nx809j-aw882xx-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/aw882xx-dlkm/) |
| sdca_registers_dlkm | 8/8 | 18 + 0 | 2 | [Relatório](../validation/sdca-registers-dlkm-strict-upgrade-candidate.json) · [Fontes e origem](../references/nx809j-sdca-registers-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/sdca-registers-dlkm/) |
| snd_event_dlkm | 8/8 | 13 + 0 | 6 | [Relatório](../validation/snd-event-dlkm-strict-upgrade-candidate.json) · [Fontes e origem](../references/nx809j-snd-event-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/snd-event-dlkm/) |
| swr_dlkm | 44/44 | 42 + 0 | 30 | [Relatório](../validation/swr-dlkm-strict-upgrade-candidate.json) · [Fontes e origem](../references/nx809j-swr-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/swr-dlkm/) |
| wcd9378_slave_dlkm | 11/11 | 24 + 6 | 0 | [Relatório](../validation/wcd9378-slave-dlkm-strict-upgrade-candidate.json) · [Fontes e origem](../references/nx809j-wcd9378-slave-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/wcd9378-slave-dlkm/) |
| wcd938x_slave_dlkm | 12/12 | 23 + 6 | 0 | [Relatório](../validation/wcd938x-slave-dlkm-strict-upgrade-candidate.json) · [Fontes e origem](../references/nx809j-wcd938x-slave-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/wcd938x-slave-dlkm/) |
| wcd939x_slave_dlkm | 14/14 | 23 + 6 | 1 | [Relatório](../validation/wcd939x-slave-dlkm-strict-upgrade-candidate.json) · [Fontes e origem](../references/nx809j-wcd939x-slave-dlkm-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/wcd939x-slave-dlkm/) |

## SoundWire

A configuração anterior aplicava um mapa de símbolos que colidia com os nomes emitidos pelo compilador atual. A comparação direta das seções e relocações passou sem esse mapa. O mapa histórico permanece no repositório.

The former symbol map collided with names emitted by the current compiler. Direct section and relocation comparison passed without the map. The historical map is retained.

## Reprodução

Use o compilador Android 12833971 e o ambiente descrito na [revisão estrita](strict-provider-upgrades.md). A união verificada de módulos de vendor_dlkm e vendor_boot pode ser preparada com [este utilitário](../tools/prepare_verified_stock_union.py). Ele exige o SHA-256 da imagem de entrada e verifica cada módulo contra o inventário.
