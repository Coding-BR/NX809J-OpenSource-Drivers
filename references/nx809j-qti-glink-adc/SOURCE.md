# qti-glink-adc · Sources / Fontes

[Qualcomm Glink ADC source](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/iio/adc/qti-glink-adc.c) and [PMIC Glink header](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/include/linux/soc/qcom/qti_pmic_glink.h) at `e3790eee85fb8ebee9df53b6fe198980b5a76467`. Both GPL-2.0-only.

- `qti-glink-adc.c` blob `21f2e208303f83ee2a20d6ed3f46c032221d0bb9`, SHA-256 `0ff79fcfebaf25d2e221cded46498ccf3847579311cd5598f384f21c33db9e0f`
- `qti_pmic_glink.h` blob `c036d5a6f82cc0fea3cc0d1685e15e96957d974a`, SHA-256 `a1d6a70007391059ed6c9f42c9279256d1dfadb36ab807715a72393d00dd13a9`

The candidate adapts the platform removal callback to the prepared kernel's void return. The standalone build enables the external PMIC Glink declarations. [Candidate](../../drivers/qti-glink-adc/) · [Patch](changes.patch) · [Symbol map](symbol-map.json).

O candidato adapta o retorno da função de remoção e habilita as declarações externas de PMIC Glink na compilação isolada.

Stock SHA-256 `c31a537071f2a996db2aff34030ff6e2c3472a5aa367c3bdfa453691c063f97d`.
