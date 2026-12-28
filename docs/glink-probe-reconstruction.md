# glink_probe · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](glink-probe-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo registra e remove conexões GLINK quando subsistemas ligam ou desligam. As 9 funções, 27 CRCs de importação, exportações, dependências e seções e relocações normalizadas coincidem com o original. Três cenários de notificação passaram no computador. A assinatura PKCS#7 local Coding-BR foi verificada.

A propriedade dos três símbolos de registro de mensagens IPC foi inferida como `qcom_ipc_logging` a partir dos metadados do original. O binário desse provedor não está disponível para comparação direta. O prefixo de versão em vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento com os subsistemas seguem sem teste. Nada foi instalado ou gravado no aparelho.

## English

**Offline comparison passed, with ABI review pending.** The module registers and unregisters GLINK connections when subsystems start or stop. All 9 functions, 27 import CRCs, exports, dependencies, and normalized sections and relocations match the original. Three host notification scenarios passed. The local Coding-BR PKCS#7 signature was verified.

Ownership of three IPC logging symbols was inferred as `qcom_ipc_logging` from original metadata. Its provider binary is unavailable for direct comparison. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and subsystem operation remain untested. Nothing was installed or written to the device.

[Fontes / Sources](../references/nx809j-glink-probe/SOURCE.md) · [Código / Code](../drivers/glink_probe/) · [Auditoria / Audit](../validation/glink-probe-candidate.json) · [Funções / Functions](../validation/glink-probe-function-comparison.json) · [Seções / Sections](../validation/glink-probe-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-glink-probe.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/glink_probe.ko PROVIDERS=/path/stock/modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_glink_probe.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools, and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-glink-probe-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
