# qti-glink-adc · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-glink-adc-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 8/8 funções e os 22/22 CRCs de importação coincidem. As seções e relocações comparadas coincidem. Não há exportações. A assinatura PKCS#7 local foi verificada.

O driver lê canais ADC do PMIC pelo Glink e os expõe ao IIO. Quatorze cenários simulados cobriram respostas válidas e inválidas, leitura bruta e processada, falha de escrita, timeout, erro de status, tradução de canais e remoção. A função de probe foi comparada por bytes.

A comunicação real com o PMIC, a aceitação pelo kernel e a leitura física continuam sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-qti-glink-adc/SOURCE.md) · [Código](../drivers/qti-glink-adc/) · [Auditoria](../validation/qti-glink-adc-candidate.json) · [Funções](../validation/qti-glink-adc-function-comparison.json) · [Seções](../validation/qti-glink-adc-runtime-comparison.json) · [Emulação](../validation/qti-glink-adc-emulation.json) · [Certificado](../certificates/coding-br-qti-glink-adc.pem)

## English

**Offline comparison passed.** All 8/8 functions and 22/22 import CRCs match. Compared sections and relocations match. There are no exports. The local PKCS#7 signature was verified.

The driver reads PMIC ADC channels over Glink and exposes them through IIO. Fourteen simulated cases covered valid and invalid responses, raw and processed reads, write failure, timeout, status error, channel translation and removal. Probe function bytes were compared.

Real PMIC communication, kernel acceptance and physical readings remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-qti-glink-adc/SOURCE.md) · [Code](../drivers/qti-glink-adc/) · [Audit](../validation/qti-glink-adc-candidate.json) · [Functions](../validation/qti-glink-adc-function-comparison.json) · [Sections](../validation/qti-glink-adc-runtime-comparison.json) · [Emulation](../validation/qti-glink-adc-emulation.json) · [Certificate](../certificates/coding-br-qti-glink-adc.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti-glink-adc.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qti_glink_adc.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
