# SMEM, CPUCP, RTC e TZMEM / Source comparisons

| Módulo / Module | Funções / Functions | CRCs importados / Imports | CRCs exportados / Exports |
| --- | ---: | ---: | ---: |
| smem | 21/21 | 24/24 | 8/8 |
| qcom_cpucp | 14/14 | 22/22 | 0 |
| rtc-pm8xxx | 11/11 | 29/29 | 0 |
| qcom_tzmem | 9/9 | 26/26 | 7/7 |

As fontes OnePlusOSS fixadas nos [manifestos](../references/nx809j-boot-candidates) reproduziram as funções, seções e relocações normalizadas e os metadados verificados. Todos os CRCs importados foram gerados de objetos do kernel local. As candidatas permanecem sem assinatura, sem instalação ou carregamento. A aceitação pelo kernel e o funcionamento físico seguem sem teste.

## English

The pinned OnePlusOSS sources matched function bytes, normalized sections and relocations, checked metadata, and CRCs generated from local kernel objects. Candidates remain unsigned and uninstalled. Kernel acceptance and hardware operation remain untested.

[Reports](../validation)
