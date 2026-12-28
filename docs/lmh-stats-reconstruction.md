# lmh_stats · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](lmh-stats-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** Estatísticas térmicas de frequência da CPU. 13/13 funções, 34/34 CRCs de importação, 0/0 exportações e seções e relocações normalizadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada. 5 verificações locais passaram.

A comparação cobre o código compilado e os dados normalizados. Os testes de hardware e integração continuam pendentes. O prefixo de release de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e a operação com hardware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-lmh-stats/SOURCE.md) · [Código](../drivers/lmh_stats/) · [Auditoria](../validation/lmh-stats-candidate.json) · [Funções](../validation/lmh-stats-function-comparison.json) · [Seções](../validation/lmh-stats-runtime-comparison.json) · [Certificado](../certificates/coding-br-lmh-stats.pem)

## English

**Offline comparison passed.** CPU thermal frequency statistics. All 13 functions, 34 import CRCs, 0 exports, and normalized sections and relocations match. The local Coding-BR PKCS#7 signature was verified. 5 host checks passed.

The comparison covers compiled code and normalized data. Hardware and integration tests remain pending. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and hardware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-lmh-stats/SOURCE.md) · [Code](../drivers/lmh_stats/) · [Audit](../validation/lmh-stats-candidate.json) · [Functions](../validation/lmh-stats-function-comparison.json) · [Sections](../validation/lmh-stats-runtime-comparison.json) · [Certificate](../certificates/coding-br-lmh-stats.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/lmh_stats.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_lmh_stats.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.
