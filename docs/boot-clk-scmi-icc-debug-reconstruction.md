# clk-scmi e icc-debug

As duas candidatas foram compiladas localmente com Android Clang r536225 e o kernel preparado 6.12.23. A comparação exige funções em bytes brutos, seções e relocações normalizadas, metadados e CRCs de importação e exportação. Os CRCs dos provedores foram produzidos a partir de objetos do kernel.

| Módulo | Funções | Importações | Exportações |
| --- | --- | --- | --- |
| clk-scmi | 16/16 | 12/12 | 0 |
| icc-debug | 8/8 | 21/21 | 2/2 |

As candidatas estão sem assinatura e não foram instaladas ou carregadas. A aceitação pelo kernel e o funcionamento físico permanecem sem teste.

Fontes e hashes estão nos [manifestos](../references/nx809j-boot-candidates) e os resultados em [validation](../validation). Para reproduzir, configure os caminhos conforme o [processo de compilação](boot-qseecom-dma-reconstruction.md) e execute `tools/build_boot_candidate.sh clk-scmi` ou `tools/build_boot_candidate.sh icc-debug` com um diretório OUT novo.

## English

Both candidates were compiled offline. Function bytes, normalized sections and relocations, metadata and version CRCs match. Kernel provider CRCs were generated from compiled kernel objects. The candidates are unsigned and were not installed or loaded. Kernel acceptance and physical operation remain untested.
