# Fontes Qualcomm em revisão / Qualcomm source review

## Português

Os ensaios abaixo usaram a revisão OnePlus SM8850 `d56830f69fa7cdda22716d65c8a7c89848938cf2`. As comparações são exploratórias e permanecem fora do índice de candidatas aprovadas.

| Fonte | SHA-256 | Funções coincidentes | Resultado |
| --- | --- | ---: | --- |
| [ice.c](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/ice.c) | `d7c60c74becda58a2aba98a1f7f42d71c839679770e89f8f19148301b586451e` | 12/17 | Layout divergente |
| [qcom-iommu-util.c](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/iommu/qcom-iommu-util.c) | `e02ad11b646e1b5448b226f8c2bee34235ee29ff32f458aa24bda0d0dd64f72c` | 19/110 | Layout divergente |
| [qcom-iommu-debug.c](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/iommu/qcom-iommu-debug.c) | `2e854786af3b1ac6bca02a83f54808cd4bdace0095f0f9d27823aa328bf07ff8` | 14/36 | Layout divergente |
| [clk-rpmh.c](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/clk/qcom/clk-rpmh.c) | `cc4f140e528a0a3fb37d60a2cdb25d8058c5e67c80ed6e0594131123a73afd4b` | 6/13 | Layout divergente |

Os ensaios selecionaram cabeçalhos do fornecedor e forneceram CRCs do original para diagnóstico. O ensaio de ICE também selecionou a API de crypto do kernel. O `qcom-iommu-util` habilitou a configuração de módulo. Para `clk-rpmh`, os includes de RPMh e device tree foram selecionados explicitamente. Esses resultados exigem revisão adicional dos dados, relocações e dependências.

Uma alternativa [Nubia ICE](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/soc/qcom/ice.c), SHA-256 `f9c9fecfbd8eefd333e5a8ada0a3119f8c7842466eb98d6653ea62fa8fcb198f`, coincidiu em 6/17 funções e também divergiu no layout. Nenhum módulo foi instalado ou carregado.

## English

The table records exploratory builds against pinned OnePlus SM8850 sources. Vendor headers and stock import CRCs were used for diagnostics. The ICE probe selected the kernel crypto API, the IOMMU utility enabled its module configuration, and the RPMh clock probe explicitly selected the RPMh and device-tree headers. The alternative Nubia ICE source matched 6/17 functions. All layouts differed and further review is required. No module was installed or loaded.
