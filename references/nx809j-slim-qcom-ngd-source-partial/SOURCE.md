# Fontes SLIMbus NGD / SLIMbus NGD sources

## Português

O controlador, o cabeçalho privado e o rastreamento vêm da revisão fixa [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/slimbus). Os arquivos mantêm os avisos de licença originais.

- [qcom-ngd-ctrl.c](https://raw.githubusercontent.com/OnePlusOSS/android_kernel_oneplus_sm8850/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/slimbus/qcom-ngd-ctrl.c) · SHA-256 `86687cd498c27f32e5944f88a563b3d12eb35da3652fb82027c233c1f92b619f`
- [slimbus.h](https://raw.githubusercontent.com/OnePlusOSS/android_kernel_oneplus_sm8850/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/slimbus/slimbus.h) · SHA-256 `c83d90e742dbb83bb4b1a0aea3232d9a43ecba2d16d13c017fa63a63ff6bde23`
- [trace.h](https://raw.githubusercontent.com/OnePlusOSS/android_kernel_oneplus_sm8850/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/slimbus/trace.h) · SHA-256 `19f81208036832c9131ba528ed9c261387d59b317c985f461a0f76ae2522f04a`

O Makefile local permite a compilação isolada. Os cabeçalhos públicos SLIMbus e IPC vieram da [mesma revisão](../nx809j-slimbus/SOURCE.md). O cabeçalho de rastreamento Remoteproc vem da [cadeia Remoteproc](../nx809j-rproc-qcom-common/SOURCE.md). Os hashes efetivos estão em [sources.json](sources.json), e as unidades do kernel em [kernel-providers.json](kernel-providers.json).

## English

The controller, private header and trace header come unchanged from the pinned OnePlus revision above. The local Makefile enables a standalone build. Public SLIMbus and IPC headers come from the same revision. The Remoteproc trace header follows the linked Remoteproc source provenance. The manifests pin the exact build inputs.
