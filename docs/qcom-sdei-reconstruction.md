# qcom_sdei · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-sdei-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com firmware pendente.** O driver registra eventos SDEI e captura registros por CPU. As 7/7 funções, 14/14 CRCs de importação e seções e relocações normalizadas coincidem com o original. Nenhuma exportação foi encontrada. A assinatura Coding-BR PKCS#7 foi verificada na candidata anterior.

A captura por CPU e o tratamento do evento de watchdog foram reconstruídos com base no código de máquina original. Seis verificações de host, dez cenários de ciclo de vida ARM64 e dois de callbacks passaram com serviços simulados. Duas compilações limpas coincidiram. O evento real e a execução do firmware seguem sem teste. O vermagic coincide na configuração isolada. O BTF não foi gerado por falta de vmlinux. A candidata desta revisão não foi assinada. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-qcom-sdei/SOURCE.md) · [Código](../drivers/qcom_sdei/) · [Auditoria](../validation/qcom-sdei-candidate.json) · [Funções](../validation/qcom-sdei-function-comparison.json) · [Seções](../validation/qcom-sdei-runtime-comparison.json) · [Certificado](../certificates/coding-br-qcom-sdei.pem)

## English

**Offline comparison passed, with firmware testing pending.** The driver registers SDEI events and captures per-CPU registers. All 7 functions, 14 import CRCs, and normalized sections and relocations match the original. No exports were found. The earlier candidate’s Coding-BR PKCS#7 signature was verified.

Per-CPU capture and the watchdog event callback were reconstructed from the original machine code. Six host checks, ten ARM64 lifecycle cases and two callback cases passed with simulated services. Two clean builds matched. Real events and firmware execution remain untested. Vermagic matches in the isolated configuration. BTF was not generated without vmlinux. The candidate in this review was not signed. Nothing was installed or written to the device.

[Sources](../references/nx809j-qcom-sdei/SOURCE.md) · [Code](../drivers/qcom_sdei/) · [Audit](../validation/qcom-sdei-candidate.json) · [Functions](../validation/qcom-sdei-function-comparison.json) · [Sections](../validation/qcom-sdei-runtime-comparison.json) · [Certificate](../certificates/coding-br-qcom-sdei.pem)

[Nova revisão / New review](../validation/qcom-sdei-offline-review.json) · [ARM64](../validation/qcom-sdei-offline-arm64.json) · [CRCs](../validation/qcom-sdei-offline-versions.json) · [Runtime](../validation/qcom-sdei-offline-runtime.json) · [Metadados / Metadata](../validation/qcom-sdei-offline-metadata.json)

SHA-256 `5b51b70b1a36abed1681e8b38a68730dafa883ba15e8608eb368bdcd00cd5dd4`. O teste simula a captura de CPU e a chamada HVC. / The test simulates CPU capture and HVC.

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_sdei.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_sdei.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qcom-sdei-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
