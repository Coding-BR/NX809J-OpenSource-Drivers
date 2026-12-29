# proxy-consumer, debug-regulator e qcom_llcc_pmu

As três candidatas foram compiladas e comparadas localmente com os módulos originais. Passaram nas comparações de bytes de funções, seções e relocações normalizadas, metadados e CRCs. Os CRCs de importação foram gerados a partir de objetos do kernel.

| Módulo | Funções | Importações | Exportações |
| --- | --- | --- | --- |
| proxy-consumer | 10/10 | 24/24 | 5/5 |
| debug-regulator | 31/31 | 56/56 | 4/4 |
| qcom_llcc_pmu | 15/15 | 28/28 | 1/1 |

As candidatas estão sem assinatura e não foram carregadas nem instaladas. A aceitação pelo kernel e o funcionamento físico permanecem sem teste.

As fontes fixadas e os hashes estão nos [manifestos](../references/nx809j-boot-candidates). As comparações estão em [validation](../validation). Para reproduzir, siga o [processo de compilação](boot-qseecom-dma-reconstruction.md) e execute `tools/build_boot_candidate.sh` com o nome do módulo e um diretório OUT novo. As opções de configuração específicas estão nos Makefiles.

## English

All three candidates match function bytes, normalized runtime sections and relocations, metadata and symbol versions offline. Import CRCs were generated from compiled kernel objects. The candidates remain unsigned and uninstalled. Kernel acceptance and physical operation remain untested.
