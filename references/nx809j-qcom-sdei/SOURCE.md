# qcom_sdei · Fontes / Sources

## Português

A base é [OnePlus SM8850, revisão fixada](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/qcom_sdei.c). A captura de registradores por CPU e os callbacks foram reconstruídos a partir da desmontagem do módulo original NX809J. O código de reset exportado pela base não aparece no original. O [patch](changes.patch) registra as diferenças. Os hashes estão em [sources.json](sources.json).

## English

The base is [the pinned OnePlus SM8850 revision](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/qcom_sdei.c). Per-CPU register capture and callbacks were reconstructed from the NX809J stock module disassembly. The reset export in the base is absent from the original. The [patch](changes.patch) records the differences. Hashes are in [sources.json](sources.json).
