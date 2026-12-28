# leds-qcom-lpg · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](leds-qcom-lpg-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 24/24 funções, os 38/38 CRCs de importação, os bytes das seções de execução verificadas e as relocações coincidem. Duas compilações independentes produziram o mesmo arquivo antes da assinatura Coding-BR. A assinatura PKCS#7 foi validada e passaram 2124 cenários ARM64.

O fonte SM8850 usa liberação explícita dos nós da árvore de dispositivos nos caminhos de erro. A inicialização, os 27 objetos constantes, o preenchimento e os dados de desenrolamento agora coincidem. Além de oito verificações em C, a emulação testa 402 períodos de PWM normal e 1.722 de alta resolução. Ambos os binários preservam a limitação do cálculo de erro em 32 bits para períodos longos. Para uma solicitação de 24.576 segundos em alta resolução, ambos retornam 10.239,375 segundos. Os LEDs físicos não foram acionados.

O SHA-256 do arquivo no NX809J e o Build ID em execução correspondem ao original. A versão recompilada usa o prefixo de kernel em execução e o original usa `6.12.23-maybe-dirty-4k`. As demais opções de `vermagic` coincidem. Os CRCs importados vêm da tabela diagnóstica. O novo arquivo não foi carregado. A aceitação pelo kernel e o funcionamento físico continuam pendentes.

## English

**Offline comparison passed.** All 24/24 functions, 38/38 import CRCs, selected runtime section bytes and relocations match. Two independent builds produced identical unsigned files. The Coding-BR PKCS#7 signature was verified and 2124 ARM64 cases passed.

The SM8850 code releases device-tree nodes explicitly on error. Probe, all 27 constant objects, padding and unwind data now match. Eight C checks supplement 402 regular and 1,722 high-resolution PWM cases. Both binaries retain the 32-bit error calculation limitation at long periods. For a high-resolution request of 24,576 seconds, both return 10,239.375 seconds. No physical LEDs were exercised.

The installed file hash and running build ID match the original. The rebuild uses the running kernel release prefix while the original uses `6.12.23-maybe-dirty-4k`. Other vermagic flags match. Import CRCs use the diagnostic symbol table. The rebuilt file was never loaded. Kernel acceptance and hardware functionality remain untested.

## Evidências / Evidence

[Fontes / Sources](../references/linux-leds-qcom-lpg/SOURCE.md) · [Código / Code](../drivers/leds_qcom_lpg/) · [Referência no aparelho / Device reference](../references/oneplus-sm8850-recovery/device-reference.json) · [Compilação / Build](../tools/build_leds_qcom_lpg.sh) · [Reprodução / Reproduction](../references/oneplus-sm8850-recovery/SOURCE.md)

[Auditoria / Audit](../validation/leds-qcom-lpg-candidate.json) · [Funções / Functions](../validation/leds-qcom-lpg-function-comparison.json) · [Seções / Sections](../validation/leds-qcom-lpg-runtime-comparison.json) · [Dependências / Dependencies](../validation/leds-qcom-lpg-checks.json) · [Emulação / Emulation](../validation/leds-qcom-lpg-emulation.json) · [Repetição / Repeat builds](../validation/leds-qcom-lpg-reproducibility.json) · [Certificado / Certificate](../certificates/coding-br-leds-qcom-lpg.pem) · [Versão anterior / Previous result](https://github.com/Coding-BR/NX809J-OpenSource-Drivers/blob/1d0926a8b108ab0a0fe7bbfd534e28b151284879/docs/leds-qcom-lpg-reconstruction.md)
