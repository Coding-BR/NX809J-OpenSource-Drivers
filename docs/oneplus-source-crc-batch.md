# Fontes alternativas SM8850 e CRCs / Alternative SM8850 sources and CRCs

| Módulo / Module | Imagem de referência / Reference image | Funções / Functions | CRCs importados / Imports | CRCs exportados / Exports |
| --- | --- | ---: | ---: | ---: |
| qcom_scmi_client | vendor_boot | 5/5 | 6/6 | 2/2 |
| qcom-spmi-temp-alarm | vendor_dlkm | 20/20 | 27/27 | 0 |
| mpam_msc | vendor_dlkm | 19/19 | 8/8 | 15/15 |
| qcom_ramdump | vendor_dlkm | 8/8 | 35/35 | 6/6 |
| gunyah_trace | vendor_dlkm | 12/12 | 42/42 | 0 |
| cpuss_telemetry | vendor_dlkm | 13/13 | 35/35 | 2/2 |

As funções coincidem em bytes brutos. As comparações de seções e relocações normalizadas, metadados e CRCs também passaram. Todos os CRCs importados foram gerados de objetos do kernel local, com as fontes e os símbolos registrados nos manifestos.

Para `ioremap_prot`, os dois últimos módulos exigiram o objeto de `arch/arm64/mm/ioremap.c`. O objeto genérico de `mm/ioremap.c` fornece `iounmap`, mas não fornece o CRC ARM64 de `ioremap_prot`. A seleção foi confirmada com o gerador de CRCs e o módulo original.

As fontes públicas foram obtidas das árvores OnePlusOSS e LineageOS nas revisões fixadas nos manifestos. A proveniência por arquivo, os hashes e as opções de compilação estão em [boot](../references/nx809j-boot-candidates) e [vendor](../references/nx809j-vendor-candidates). Os [relatórios](../validation) registram os resultados e os provedores. As candidatas permanecem sem assinatura. Nenhuma foi instalada ou carregada. A aceitação pelo kernel e o funcionamento físico seguem sem teste.

## English

All six candidates matched the reference function bytes, normalized runtime sections and relocations, metadata, and import and export CRCs. Import CRCs were generated from local kernel objects. The ARM64 object provides `ioremap_prot` while the generic object provides `iounmap`. Per-file public source revisions, hashes and build options are in the manifests. Candidates remain unsigned and uninstalled. Kernel acceptance and physical operation remain untested.
