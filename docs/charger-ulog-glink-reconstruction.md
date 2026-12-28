# charger-ulog-glink · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](charger-ulog-glink-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo fornece registros de carregamento por PMIC GLINK. As 18/18 funções, os 34/34 CRCs de importação e as seções e relocações comparadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada. Doze verificações de formato de mensagem passaram no computador.

Os três CRCs de PMIC GLINK coincidem com as exportações do binário original `qti_pmic_glink`. Os três CRCs de logging coincidem com o original e com a tabela diagnóstica. A atribuição a `qcom_ipc_logging` foi inferida dos metadados de dependência. O binário original desse provedor ainda não foi localizado para conferir suas exportações.

A compilação usou uma tabela diagnóstica de símbolos. O prefixo de release de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e o funcionamento com o firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-charger-ulog-glink/SOURCE.md) · [Código](../drivers/charger_ulog_glink/) · [Auditoria](../validation/charger-ulog-glink-candidate.json) · [Funções](../validation/charger-ulog-glink-function-comparison.json) · [Seções](../validation/charger-ulog-glink-runtime-comparison.json) · [Provedores](../validation/charger-ulog-glink-provider-abi.json) · [Certificado](../certificates/coding-br-charger-ulog-glink.pem)

## English

**Offline comparison passed, with ABI review pending.** The module provides charging logs over PMIC GLINK. All 18 functions, 34 import CRCs, and compared sections and relocations match. The local Coding-BR PKCS#7 signature was verified. Twelve host message layout checks passed.

The three PMIC GLINK CRCs match original `qti_pmic_glink` exports. The three logging CRCs match the original and the diagnostic table. Ownership by `qcom_ipc_logging` was inferred from dependency metadata. Its original binary has yet to be located to verify its exports.

The build used a diagnostic symbol table. The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and firmware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-charger-ulog-glink/SOURCE.md) · [Code](../drivers/charger_ulog_glink/) · [Audit](../validation/charger-ulog-glink-candidate.json) · [Functions](../validation/charger-ulog-glink-function-comparison.json) · [Sections](../validation/charger-ulog-glink-runtime-comparison.json) · [Providers](../validation/charger-ulog-glink-provider-abi.json) · [Certificate](../certificates/coding-br-charger-ulog-glink.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/charger-ulog-glink.ko GLINK_PROVIDER=/path/qti_pmic_glink.ko \
OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python bash tools/build_charger_ulog_glink.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-charger-ulog-glink-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
