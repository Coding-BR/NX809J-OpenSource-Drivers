# rproc_qcom_common · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](rproc-qcom-common-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo fornece auxiliares Qualcomm para remoteproc, GLINK, SMD, notificações SSR e minidump. As 48/48 funções têm bytes idênticos aos do original. Os 82/82 CRCs de importação, as 22/22 exportações e as seções e relocações normalizadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada e 14 verificações de formato de minidump passaram no computador.

Os CRCs de sete símbolos foram conferidos nas exportações dos binários originais de `qcom_glink_smem`, `qcom_glink` e `qcom_smd`. O CRC de `qcom_smem_get` coincide com o original, mas a propriedade do provedor `smem` foi inferida das dependências. O binário original desse provedor ainda precisa ser localizado.

A compilação usou uma tabela diagnóstica de símbolos. O tempo de espera SSR de 10.000 ms foi inferido por comparação com o binário. A comparação estrita difere em etiquetas de alocação associadas a linhas de origem. O prefixo de release de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e a operação com o firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-rproc-qcom-common/SOURCE.md) · [Código](../drivers/rproc_qcom_common/) · [Auditoria](../validation/rproc-qcom-common-candidate.json) · [Funções](../validation/rproc-qcom-common-function-comparison.json) · [Seções](../validation/rproc-qcom-common-runtime-comparison.json) · [Provedores](../validation/rproc-qcom-common-provider-abi.json) · [Certificado](../certificates/coding-br-rproc-qcom-common.pem)

## English

**Offline comparison passed, with ABI review pending.** The module provides Qualcomm remoteproc, GLINK, SMD, SSR notification and minidump helpers. All 48 functions have identical bytes to the original. All 82 import CRCs, 22 exports, and normalized sections and relocations match. The local Coding-BR PKCS#7 signature was verified and 14 host minidump layout checks passed.

Seven symbol CRCs were checked against exports from the original `qcom_glink_smem`, `qcom_glink` and `qcom_smd` binaries. The `qcom_smem_get` CRC matches the original, but ownership by the `smem` provider was inferred from dependencies. Its original binary remains to be located.

The build used a diagnostic symbol table. The 10,000 ms SSR timeout was inferred through binary comparison. Strict comparison differs in allocation tags associated with source lines. The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and firmware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-rproc-qcom-common/SOURCE.md) · [Code](../drivers/rproc_qcom_common/) · [Audit](../validation/rproc-qcom-common-candidate.json) · [Functions](../validation/rproc-qcom-common-function-comparison.json) · [Sections](../validation/rproc-qcom-common-runtime-comparison.json) · [Providers](../validation/rproc-qcom-common-provider-abi.json) · [Certificate](../certificates/coding-br-rproc-qcom-common.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/rproc_qcom_common.ko GLINK_SMEM_PROVIDER=/path/qcom_glink_smem.ko \
GLINK_PROVIDER=/path/qcom_glink.ko SMD_PROVIDER=/path/qcom_smd.ko \
OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_rproc_qcom_common.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-rproc-qcom-common-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
