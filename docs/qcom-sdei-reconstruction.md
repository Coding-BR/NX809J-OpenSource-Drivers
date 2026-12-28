# qcom_sdei · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação offline aprovada, com firmware pendente.** O driver registra eventos SDEI e captura registros por CPU. As 7/7 funções, 14/14 CRCs de importação e seções e relocações normalizadas coincidem com o original. Nenhuma exportação foi encontrada. A assinatura local Coding-BR PKCS#7 foi verificada.

A captura por CPU e o tratamento do evento de watchdog foram reconstruídos com base no código de máquina original. Seis verificações com CPUs e firmware simulados passaram. O evento real e a execução do firmware seguem sem teste. O prefixo de release de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-qcom-sdei/SOURCE.md) · [Código](../drivers/qcom_sdei/) · [Auditoria](../validation/qcom-sdei-candidate.json) · [Funções](../validation/qcom-sdei-function-comparison.json) · [Seções](../validation/qcom-sdei-runtime-comparison.json) · [Certificado](../certificates/coding-br-qcom-sdei.pem)

## English

**Offline comparison passed, with firmware testing pending.** The driver registers SDEI events and captures per-CPU registers. All 7 functions, 14 import CRCs, and normalized sections and relocations match the original. No exports were found. The local Coding-BR PKCS#7 signature was verified.

Per-CPU capture and the watchdog event callback were reconstructed from the original machine code. Six checks with simulated CPUs and firmware passed. Real events and firmware execution remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the device.

[Sources](../references/nx809j-qcom-sdei/SOURCE.md) · [Code](../drivers/qcom_sdei/) · [Audit](../validation/qcom-sdei-candidate.json) · [Functions](../validation/qcom-sdei-function-comparison.json) · [Sections](../validation/qcom-sdei-runtime-comparison.json) · [Certificate](../certificates/coding-br-qcom-sdei.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_sdei.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_sdei.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.
