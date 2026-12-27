# phy-qcom-qmp-combo · Fontes / Sources

## Português

A base C veio do pacote original NX809J em `kernel_platform/common/drivers/phy/qualcomm/phy-qcom-qmp-combo.c`. Os 41 cabeçalhos vieram da mesma pasta e permanecem idênticos aos originais. O [manifesto](sources.json) registra caminho, SHA-256, Git blob, licença e URL de cada arquivo. Os 42 Git blobs foram conferidos na revisão pública `efee6f411184886b0fbdaf63fc9db36b3ed96036` de [android_kernel_nubia_sm8850_qwjujube](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube). Os avisos de autoria e GPL-2.0 foram preservados.

O [C original](phy-qcom-qmp-combo.c) está arquivado para comparação. O [candidato](../../drivers/phy_qcom_qmp_combo/phy-qcom-qmp-combo.c) contém adaptações de resets, clocks, energia e seleção SM8850. O [patch](../../drivers/phy_qcom_qmp_combo/reconstruction.patch) mostra as alterações no C.

As 117 entradas USB e os offsets V8 do [cabeçalho gerado](../../drivers/phy_qcom_qmp_combo/phy-qcom-qmp-combo-sm8850-data.h) foram extraídos do módulo original local com SHA-256 `88ab1db6f9a9abe93c0f4b9099abe82a3a2cf267a415d91fac925f88c1acacc2`. O [extrator](../../tools/extract_phy_qcom_qmp_combo_data.py) exige esse hash. Os valores numéricos preservam a ordem e as máscaras de faixa observadas.

A busca pública também encontrou uma [referência sobre o port Linux do TB323FU](https://github.com/astroskyoffical/nx809j-mainline-linux-porting/blob/main/docs/tb323fu-kernel-reuse.md). Apenas o resultado da busca foi revisado. Nenhum código dessa referência entrou no candidato.

## English

The C baseline came from the original NX809J package at `kernel_platform/common/drivers/phy/qualcomm/phy-qcom-qmp-combo.c`. The 41 headers came from the same directory and remain byte-identical to the originals. The [manifest](sources.json) records each file's path, SHA-256, Git blob, license and URL. All 42 Git blobs were checked against public revision `efee6f411184886b0fbdaf63fc9db36b3ed96036` of [android_kernel_nubia_sm8850_qwjujube](https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube). Original authorship and GPL-2.0 notices remain intact.

The [original C](phy-qcom-qmp-combo.c) is retained for comparison. The [candidate](../../drivers/phy_qcom_qmp_combo/phy-qcom-qmp-combo.c) adapts reset, clock, power and SM8850 selection paths. The [patch](../../drivers/phy_qcom_qmp_combo/reconstruction.patch) records the C changes.

The 117 USB entries and V8 offsets in the [generated header](../../drivers/phy_qcom_qmp_combo/phy-qcom-qmp-combo-sm8850-data.h) were extracted from the local original module with SHA-256 `88ab1db6f9a9abe93c0f4b9099abe82a3a2cf267a415d91fac925f88c1acacc2`. The [extractor](../../tools/extract_phy_qcom_qmp_combo_data.py) requires that hash. Numeric values preserve the observed order and lane masks.

A public search also found a [TB323FU Linux port reference](https://github.com/astroskyoffical/nx809j-mainline-linux-porting/blob/main/docs/tb323fu-kernel-reuse.md). Only the search result was reviewed. No code from that reference was used.
