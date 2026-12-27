# qcom-vadc-common · Fontes / Sources

A fonte selecionada é [qcom-vadc-common.c do Sony Xperia Development](https://github.com/sonyxperiadev/kernel/blob/2d08939d0666e0a1b3e77340f0b0a2efc7dadd5e/drivers/iio/adc/qcom-vadc-common.c), revisão `2d08939d0666e0a1b3e77340f0b0a2efc7dadd5e`. O arquivo e os dois cabeçalhos foram preservados sem alterações. / The selected source and both headers are unmodified.

- [Código / Source](../../drivers/qcom_vadc_common/qcom-vadc-common.c), SPDX `GPL-2.0`
- [Cabeçalho ADC / ADC header](../../drivers/qcom_vadc_common/include/linux/iio/adc/qcom-vadc-common.h), SPDX `GPL-2.0`
- [Cabeçalho do monitor / Monitor header](../../drivers/qcom_vadc_common/include/linux/adc-tm-clients.h), SPDX `GPL-2.0-only`
- [Manifesto](sources.json) registra URLs, revisões, Git blobs, SHA-256 e caminhos locais dos três arquivos e das alternativas examinadas.

Foram comparadas também as versões OnePlus SM8750 e LineageOS SM8750. A versão Sony coincidiu nas 33 funções e nas seções e relocações verificadas. As alternativas foram compiladas em `.build/vadc-research/`. / The OnePlus and LineageOS SM8750 variants were also built and reviewed locally. They did not match all 33 function bytes.

A compilação usa os cabeçalhos fixados antes dos cabeçalhos do kernel de trabalho. O script remove as exportações próprias da tabela diagnóstica para evitar exportação duplicada no `modpost`. / The build preincludes the pinned header and removes the module's own exports from the diagnostic symbol table to avoid duplicate exports during modpost.

[Relatório / Report](../../docs/qcom-vadc-common-reconstruction.md)
