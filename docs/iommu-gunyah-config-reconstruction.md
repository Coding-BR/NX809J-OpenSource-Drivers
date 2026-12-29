# iommu-logger e gh_dbl / Configuration comparison

| Módulo / Module | Funções / Functions | CRCs importados / Imports | CRCs exportados / Exports |
| --- | ---: | ---: | ---: |
| iommu-logger | 2/2 | 13/13 | 2/2 |
| gh_dbl | 15/15 | 19/19 | 10/10 |

As fontes públicas fixadas nos manifestos coincidiram após habilitar `CONFIG_IOMMU_IO_PGTABLE_FAST` para o logger e `CONFIG_QTVM_WITH_AVF` para o double doorbell. Essas opções estão registradas nos Makefiles das candidatas.

Passaram as comparações de bytes das funções, seções e relocações normalizadas, metadados verificados e CRCs gerados de objetos do kernel. As candidatas permanecem sem assinatura. Nenhuma foi instalada ou carregada. A aceitação pelo kernel e o funcionamento físico seguem sem teste.

## English

The pinned public sources matched with `CONFIG_IOMMU_IO_PGTABLE_FAST` enabled for the logger and `CONFIG_QTVM_WITH_AVF` enabled for the double doorbell. The candidate Makefiles record these options.

Function bytes, normalized sections and relocations, checked metadata and source-built kernel CRCs match offline. The candidates remain unsigned and uninstalled. Kernel acceptance and physical operation remain untested.

[Source manifests](../references/nx809j-boot-candidates) · [Reports](../validation)
