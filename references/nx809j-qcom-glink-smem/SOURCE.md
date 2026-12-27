# GLINK SMEM · Fontes / Sources

- [OnePlus SM8850 implementation](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/rpmsg/qcom_glink_smem.c), GPL-2.0, is copied without changes.
- [Native GLINK header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/rpmsg/qcom_glink_native.h), [public GLINK header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/rpmsg/qcom_glink.h) and [IPC logging header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/ipc_logging.h) are pinned in [sources.json](sources.json).
- Alternatives tested from [Crisp](https://github.com/Crisp-los/android_kernel_xiaomi_sm8750/blob/e3790eee85fb8ebee9df53b6fe198980b5a76467/drivers/rpmsg/qcom_glink_smem.c) and [Peridot](https://github.com/Peridot-Development/kernel_xiaomi_peridot/blob/062233df735dd3db2e20aea2f7d3f87c0b1ffde2/drivers/rpmsg/qcom_glink_smem.c) did not produce the same match.

O build seleciona explicitamente o cabeçalho público da OnePlus para evitar o cabeçalho mais antigo do kernel de referência. As opções GLINK, SMEM e logging são habilitadas apenas na compilação local. / The build explicitly selects the OnePlus public header and enables GLINK, SMEM and logging for local compilation.

[Relatório / Report](../../docs/qcom-glink-smem-reconstruction.md)
