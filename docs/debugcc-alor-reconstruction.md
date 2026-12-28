# debugcc-alor · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação offline com revisão de ABI pendente.** Relógios de depuração Alor. 2/2 funções, 12/12 CRCs de importação, 0/0 exportações e seções e relocações normalizadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada. 9 verificações locais passaram.

Os provedores dos símbolos de depuração de relógio e do relógio dummy foram inferidos pelos metadados do original. Os binários originais desses provedores não estão disponíveis. O prefixo de release de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e a operação com hardware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-debugcc-alor/SOURCE.md) · [Código](../drivers/debugcc-alor/) · [Auditoria](../validation/debugcc-alor-candidate.json) · [Funções](../validation/debugcc-alor-function-comparison.json) · [Seções](../validation/debugcc-alor-runtime-comparison.json) · [Certificado](../certificates/coding-br-debugcc-alor.pem)

## English

**Offline comparison with ABI review pending.** Alor debug clocks. All 2 functions, 12 import CRCs, 0 exports, and normalized sections and relocations match. The local Coding-BR PKCS#7 signature was verified. 9 host checks passed.

Provider ownership for debug clock and dummy clock symbols was inferred from original metadata. Original provider binaries are unavailable. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and hardware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-debugcc-alor/SOURCE.md) · [Code](../drivers/debugcc-alor/) · [Audit](../validation/debugcc-alor-candidate.json) · [Functions](../validation/debugcc-alor-function-comparison.json) · [Sections](../validation/debugcc-alor-runtime-comparison.json) · [Certificate](../certificates/coding-br-debugcc-alor.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/debugcc-alor.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_debugcc_alor.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.
