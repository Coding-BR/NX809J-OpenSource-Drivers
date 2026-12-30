# msm_geni_serial · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](msm-geni-serial-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com ABI em revisão.** Coincidem 89/89 funções, 136/136 CRCs de importação, dependências e seções verificadas. A assinatura PKCS#7 local Coding-BR foi verificada. Passaram 6 verificações simuladas de transmissão UART.

A origem dos símbolos de `qcom_ipc_logging` foi inferida a partir da dependência do módulo original. A sondagem de tipos reproduziu os dois CRCs IPC importados. A propriedade dos símbolos segue inferida. A aceitação pelo kernel e o funcionamento físico seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI under review.** All 89/89 functions, 136/136 import CRCs, dependencies and checked sections match. The local Coding-BR PKCS#7 signature was verified. Six simulated UART transmit checks passed.

The `qcom_ipc_logging` symbol ownership was inferred from the stock module dependency. A type probe reproduced the two imported IPC CRCs. Provider ownership remains inferred. Kernel acceptance and hardware behavior remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-msm-geni-serial/SOURCE.md) · [Código / Code](../drivers/msm-geni-serial/) · [Auditoria / Audit](../validation/msm-geni-serial-candidate.json) · [Funções / Functions](../validation/msm-geni-serial-functions.json) · [Seções / Sections](../validation/msm-geni-serial-runtime.json) · [Certificado / Certificate](../certificates/coding-br-geni-ipc-abi.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/msm_geni_serial.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_msm_geni_serial.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.

[Sondagem IPC / IPC probe](../validation/ipc-logging-abi-probe.json) · [Fontes / Sources](../references/nx809j-ipc-logging-abi/SOURCE.md). Reproduza com `tools/build_ipc_logging_abi_probe.sh` e `STOCK_DIR` apontando para os módulos originais. Nunca carregue a sondagem. / Reproduce with `STOCK_DIR` pointing to the original modules. Never load the probe.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-msm-geni-serial-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.

## Revisão estrita offline / Strict offline review

A comparação com provedores recompilados passou em 89/89 funções brutas, 134 CRCs do kernel, 2 CRCs de módulos e 0 exportações. As seções e relocações normalizadas e as dependências coincidiram. Esta candidata não foi assinada ou instalada nesta revisão. A operação física permanece sem teste nesta revisão. Os ensaios anteriores permanecem como histórico.

The comparison with rebuilt providers matched raw functions, kernel and module CRCs, exports, normalized sections and relocations, and dependencies. This revision was unsigned and uninstalled. Physical behavior remains untested for this revision. Earlier trials remain historical.

[Relatório / Report](../validation/msm-geni-serial-strict-upgrade-candidate.json) · [Fontes / Sources](../references/nx809j-msm-geni-serial-source-abi/evidence.json) · [Comparações / Comparisons](../validation/strict-provider-upgrades/msm-geni-serial/)
