# cpuss_telemetry · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](cpuss-telemetry-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão pendente.** O driver lê contadores de telemetria da CPU por SCMI e cria entradas debugfs. As 13/13 funções, 35/35 CRCs de importação, 2/2 exportações e as seções e relocações normalizadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada. Sete verificações no computador passaram.

A fonte correspondente usa tamanhos de ponteiros nas chamadas de mapeamento da memória compartilhada. Os limites e o formato fornecido pelo firmware precisam de revisão antes de testes no aparelho. O caminho de remoção de debugfs também precisa ser revisado. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento com firmware real seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-cpuss-telemetry/SOURCE.md) · [Código](../drivers/cpuss_telemetry/) · [Auditoria](../validation/cpuss-telemetry-candidate.json) · [Funções](../validation/cpuss-telemetry-function-comparison.json) · [Seções](../validation/cpuss-telemetry-runtime-comparison.json) · [Certificado](../certificates/coding-br-cpuss-telemetry.pem)

## English

**Offline comparison passed, with review pending.** The driver reads CPU telemetry counters through SCMI and creates debugfs entries. All 13 functions, 35 import CRCs, 2 exports, and normalized sections and relocations match. The local Coding-BR PKCS#7 signature was verified. Seven host checks passed.

The matching source uses pointer sizes for shared-memory mapping lengths. The bounds and firmware layout require review before device tests. The debugfs removal path also needs review. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and operation with real firmware remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-cpuss-telemetry/SOURCE.md) · [Code](../drivers/cpuss_telemetry/) · [Audit](../validation/cpuss-telemetry-candidate.json) · [Functions](../validation/cpuss-telemetry-function-comparison.json) · [Sections](../validation/cpuss-telemetry-runtime-comparison.json) · [Certificate](../certificates/coding-br-cpuss-telemetry.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/cpuss_telemetry.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_cpuss_telemetry.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-cpuss-telemetry-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
