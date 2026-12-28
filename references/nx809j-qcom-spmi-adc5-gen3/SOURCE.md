# qcom-spmi-adc5-gen3 · Fontes / Sources

A fonte OnePlus SM8850 e os cabeçalhos foram fixados por revisão em [sources.json](sources.json). O inicializador `ADC5_GEN4_VPH2_PWR` foi removido da tabela `adc5_gen4_chans_pmic` após comparação com os dados e relocações do módulo original. A fonte publicada conserva as demais linhas. O cabeçalho de VADC e o vínculo de device tree são incluídos explicitamente na compilação.

The OnePlus SM8850 source and headers are pinned in [sources.json](sources.json). The `ADC5_GEN4_VPH2_PWR` initializer was removed from `adc5_gen4_chans_pmic` after comparison with the stock module's data and relocations. The remaining source lines are preserved. The VADC and device-tree headers are explicitly included during compilation.
