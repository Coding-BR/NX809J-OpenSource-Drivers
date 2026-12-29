# ucsi_qti_glink · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](ucsi-qti-glink-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo comunica o controlador UCSI USB-C por PMIC GLINK. As 17/17 funções, os 39/39 CRCs de importação, as 0 exportações e as seções e relocações normalizadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada. Doze verificações de formato de mensagem passaram no computador.

Os três CRCs de PMIC GLINK coincidem com as exportações do binário original `qti_pmic_glink`. A propriedade de logging foi inferida das dependências. O binário original de `qcom_ipc_logging` ainda precisa ser localizado para conferir suas exportações.

A compilação usou uma tabela diagnóstica de símbolos. O prefixo de release de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e a operação com o firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-ucsi-qti-glink/SOURCE.md) · [Código](../drivers/ucsi_qti_glink/) · [Auditoria](../validation/ucsi-qti-glink-candidate.json) · [Funções](../validation/ucsi-qti-glink-function-comparison.json) · [Seções](../validation/ucsi-qti-glink-runtime-comparison.json) · [Provedores](../validation/ucsi-qti-glink-provider-abi.json) · [Certificado](../certificates/coding-br-ucsi-qti-glink.pem)

## English

**Offline comparison passed, with ABI review pending.** The module communicates with the USB-C UCSI controller over PMIC GLINK. All 17 functions, 39 import CRCs, 0 exports, and normalized sections and relocations match. The local Coding-BR PKCS#7 signature was verified. Twelve host message layout checks passed.

The three PMIC GLINK CRCs match exports from the original `qti_pmic_glink` binary. Logging ownership was inferred from dependencies. The original `qcom_ipc_logging` binary remains to be located for export verification.

The build used a diagnostic symbol table. The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and firmware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-ucsi-qti-glink/SOURCE.md) · [Code](../drivers/ucsi_qti_glink/) · [Audit](../validation/ucsi-qti-glink-candidate.json) · [Functions](../validation/ucsi-qti-glink-function-comparison.json) · [Sections](../validation/ucsi-qti-glink-runtime-comparison.json) · [Providers](../validation/ucsi-qti-glink-provider-abi.json) · [Certificate](../certificates/coding-br-ucsi-qti-glink.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/ucsi_qti_glink.ko GLINK_PROVIDER=/path/qti_pmic_glink.ko \
OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python bash tools/build_ucsi_qti_glink.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-ucsi-qti-glink-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
