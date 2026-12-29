# qcom_lpm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-lpm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo governa a seleção de estados de baixa energia de CPUs e clusters. As 86 funções, 73 CRCs de importação, dependência, exportações e seções e relocações verificadas coincidem com o original. Seis verificações da decisão de bloqueio em ambiente simulado passaram. A assinatura PKCS#7 local Coding-BR foi verificada.

O provedor de `sched_lpm_disallowed_time` foi inferido como `sched-walt` a partir da dependência original. Seu binário não estava disponível para comparação direta. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o comportamento com o hardware seguem sem teste. Nada foi instalado ou gravado no aparelho.

## English

**Offline comparison passed, with ABI review pending.** This module governs low-power state selection for CPUs and clusters. All 86 functions, 73 import CRCs, dependency, exports, and checked sections and relocations match the original. Six simulated low-power gate checks passed. The local Coding-BR PKCS#7 signature was verified.

The provider of `sched_lpm_disallowed_time` was inferred as `sched-walt` from the original dependency. Its binary was unavailable for direct comparison. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and hardware operation remain untested. Nothing was installed or written to the device.

[Fontes / Sources](../references/nx809j-qcom-lpm/SOURCE.md) · [Código / Code](../drivers/qcom_lpm/) · [Auditoria / Audit](../validation/qcom-lpm-candidate.json) · [Funções / Functions](../validation/qcom-lpm-function-comparison.json) · [Seções / Sections](../validation/qcom-lpm-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-qcom-lpm.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_lpm.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_lpm.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools, and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qcom-lpm-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
