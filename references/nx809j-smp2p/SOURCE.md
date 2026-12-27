# SMP2P · Fontes / Sources

- [OnePlus SM8850 source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/smp2p.c), GPL-2.0-only. The unmodified [local copy](smp2p-oneplus.c) is the reconstruction base.
- [IPC logging header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/ipc_logging.h), GPL-2.0-only, is used by the build.
- [Manifest](sources.json) records Git blobs, SHA-256 and reviewed Nubia, Sony and OnePlus SM8750 alternatives.

A adaptação remove a instrumentação específica da OnePlus para `sleepstate_see`. A verificação `tools/verify_smp2p_sources.py` reproduz a transformação e confere o resultado. A opção de logging IPC é habilitada no build local. / The adaptation removes OnePlus-specific `sleepstate_see` instrumentation. The verification script reproduces the transformation. IPC logging is enabled in the local build.

[Relatório / Report](../../docs/smp2p-reconstruction.md)
