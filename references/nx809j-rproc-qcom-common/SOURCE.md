# rproc_qcom_common · Fontes / Sources

[URLs, licenças e hashes / URLs, licenses and hashes](sources.json)

## Português

A base é [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). O bloco de limpeza e os auxiliares de minidump vieram de [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5). A função `qcom_add_minidump_segments` veio de [LineageOS SM8650](https://github.com/LineageOS/android_kernel_qcom_sm8650/tree/90728604af8ce8d70a69a591b1121fd9f762fb75), com nomes de constantes ajustados. A exportação condicional exclusiva do OnePlus foi removida. As bases C estão preservadas e o [patch](changes-qcom_common.patch) mostra a diferença para a base OnePlus.

## English

The base is [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). Minidump cleanup and helper functions came from [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/72e3d31ff9df3fab362070468bb2d15961610fb5). The `qcom_add_minidump_segments` function came from [LineageOS SM8650](https://github.com/LineageOS/android_kernel_qcom_sm8650/tree/90728604af8ce8d70a69a591b1121fd9f762fb75), with constant names adjusted. The conditional OnePlus-only export was removed. The C bases are preserved and the [patch](changes-qcom_common.patch) records the difference from the OnePlus base.
