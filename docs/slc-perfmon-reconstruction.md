# slc_perfmon · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](slc-perfmon-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo configura contadores e filtros de desempenho SLC via SCMI. As 16/16 funções, 43/43 CRCs de importação e seções e relocações normalizadas coincidem. Não há exportações. A assinatura local Coding-BR PKCS#7 foi verificada. Oito verificações de filtros passaram no computador.

A compilação habilitou o cliente SCMI. A propriedade de get_qcom_scmi_device foi inferida como qcom_scmi_client pelos metadados do original. O binário do provedor segue indisponível. O prefixo de release de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e a operação com firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-slc-perfmon/SOURCE.md) · [Código](../drivers/slc_perfmon/) · [Auditoria](../validation/slc-perfmon-candidate.json) · [Funções](../validation/slc-perfmon-function-comparison.json) · [Seções](../validation/slc-perfmon-runtime-comparison.json) · [Certificado](../certificates/coding-br-slc-perfmon.pem)

## English

**Offline comparison passed, with ABI review pending.** The module configures SLC performance counters and filters over SCMI. All 16 functions, 43 import CRCs, and normalized sections and relocations match. There are no exports. The local Coding-BR PKCS#7 signature was verified. Eight filter checks passed on the host.

The build enabled the SCMI client. Ownership of get_qcom_scmi_device was inferred as qcom_scmi_client from original metadata. The provider binary remains unavailable. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and firmware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-slc-perfmon/SOURCE.md) · [Code](../drivers/slc_perfmon/) · [Audit](../validation/slc-perfmon-candidate.json) · [Functions](../validation/slc-perfmon-function-comparison.json) · [Sections](../validation/slc-perfmon-runtime-comparison.json) · [Certificate](../certificates/coding-br-slc-perfmon.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/slc_perfmon.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_slc_perfmon.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-slc-perfmon-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
