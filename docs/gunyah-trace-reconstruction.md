# gunyah_trace · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](gunyah-trace-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** Leitura de rastros Gunyah. 12/12 funções, 42/42 CRCs de importação, 0/0 exportações e seções e relocações normalizadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada. 4 verificações locais passaram.

A comparação cobre o código compilado e os dados normalizados. Os testes de hardware e integração continuam pendentes. O prefixo de release de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e a operação com hardware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-gunyah-trace/SOURCE.md) · [Código](../drivers/gunyah_trace/) · [Auditoria](../validation/gunyah-trace-candidate.json) · [Funções](../validation/gunyah-trace-function-comparison.json) · [Seções](../validation/gunyah-trace-runtime-comparison.json) · [Certificado](../certificates/coding-br-gunyah-trace.pem)

## English

**Offline comparison passed.** Gunyah trace reading. All 12 functions, 42 import CRCs, 0 exports, and normalized sections and relocations match. The local Coding-BR PKCS#7 signature was verified. 4 host checks passed.

The comparison covers compiled code and normalized data. Hardware and integration tests remain pending. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and hardware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-gunyah-trace/SOURCE.md) · [Code](../drivers/gunyah_trace/) · [Audit](../validation/gunyah-trace-candidate.json) · [Functions](../validation/gunyah-trace-function-comparison.json) · [Sections](../validation/gunyah-trace-runtime-comparison.json) · [Certificate](../certificates/coding-br-gunyah-trace.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/gunyah_trace.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_gunyah_trace.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.
