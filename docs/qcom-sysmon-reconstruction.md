# qcom_sysmon · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-sysmon-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O módulo coordena notificações de estado entre processadores remotos Qualcomm. As 21/21 funções coincidem em bytes, assim como os 50/50 CRCs de importação e as 4/4 exportações. As seções e relocações comparadas coincidem após normalizar os números de linha das tags de alocação. A assinatura local Coding-BR PKCS#7 foi verificada.

O código foi ajustado ao formato SSCTL observado no binário. A tentativa de repetição legada foi removida e o comprimento do nome passou a ocupar um byte. Os 8 CRCs do provedor QMI e os 2 CRCs de rastreamento de `rproc_qcom_common` coincidem com as exportações originais. Doze verificações de esquema passaram no computador.

A compilação usou uma tabela diagnóstica de símbolos. O prefixo de release de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e a comunicação com o firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-qcom-sysmon/SOURCE.md) · [Código](../drivers/qcom_sysmon/) · [Auditoria](../validation/qcom-sysmon-candidate.json) · [Funções](../validation/qcom-sysmon-function-comparison.json) · [Seções](../validation/qcom-sysmon-runtime-comparison.json) · [Provedores](../validation/qcom-sysmon-provider-abi.json) · [Certificado](../certificates/coding-br-qcom-sysmon.pem)

## English

**Offline comparison passed.** The module coordinates state notifications between Qualcomm remote processors. All 21 functions match in bytes, as do all 50 import CRCs and all 4 exports. Compared sections and relocations match after normalizing allocation-tag line numbers. The local Coding-BR PKCS#7 signature was verified.

The source was adapted to the SSCTL format observed in the binary. The legacy retry was removed and the name length is one byte. Eight QMI provider CRCs and two tracing CRCs from `rproc_qcom_common` match the original exports. Twelve host schema checks passed.

The build used a diagnostic symbol table. The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and firmware communication remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-qcom-sysmon/SOURCE.md) · [Code](../drivers/qcom_sysmon/) · [Audit](../validation/qcom-sysmon-candidate.json) · [Functions](../validation/qcom-sysmon-function-comparison.json) · [Sections](../validation/qcom-sysmon-runtime-comparison.json) · [Providers](../validation/qcom-sysmon-provider-abi.json) · [Certificate](../certificates/coding-br-qcom-sysmon.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_sysmon.ko QMI_PROVIDER=/path/qmi_helpers.ko \
RPROC_PROVIDER=/path/rproc_qcom_common.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_sysmon.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools, and host C compiler are required. The script produces an unsigned local candidate.
