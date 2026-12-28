# Adreno governor ABI · Fontes / Sources

As declarações selecionadas de SCM/DCVS e QTEE foram comparadas com os cabeçalhos públicos do [kernel OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). A implementação SCM também foi consultada. Os endereços e hashes dos arquivos consultados estão em [sources.json](sources.json). As declarações locais de compilação foram preservadas.

A sondagem de tipos [local](../../drivers/governor_msm_adreno_tz/abi_probe.c) reproduziu os 12 CRCs importados do original. [Resultado](../../validation/governor-msm-adreno-tz-abi-probe.json). O binário do provedor `qcom-scm` não estava disponível na coleta. A atribuição de símbolos SCM e QTEE ao provedor foi inferida da dependência declarada. A sondagem nunca deve ser carregada.

Selected SCM/DCVS and QTEE declarations were checked against public headers from the [OnePlus SM8850 kernel](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). The SCM implementation was also consulted. [URLs and hashes](sources.json) identify the files reviewed. Local build declarations were retained.

The [local type probe](../../drivers/governor_msm_adreno_tz/abi_probe.c) reproduced all 12 stock import CRCs. [Result](../../validation/governor-msm-adreno-tz-abi-probe.json). The `qcom-scm` provider binary was unavailable in the collection. SCM and QTEE symbol ownership was inferred from the declared dependency. Never load the probe.
