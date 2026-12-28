# qti_qmi_sensor_v2 · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-qmi-sensor-v2-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 18/18 funções e os 41/41 CRCs de importação coincidem. As seções e relocações selecionadas coincidem após normalização dos objetos e linhas de alocação. A assinatura PKCS#7 local foi verificada.

O driver registra sensores térmicos recebidos por QMI. Dez cenários simulados cobriram mudança de modo, limpeza dos estados de refrigeração e cálculo de tendência com temperaturas dentro e fora da histerese.

A adaptação usa as estruturas térmicas privadas do kernel preparado e listas por ponto de disparo. Foram removidos o callback de histerese ausente no alvo e quatro nomes finais de sensores que não constam na tabela original. A remoção de plataforma segue a assinatura do kernel alvo. A comunicação com sensores, a refrigeração física e a aceitação pelo kernel permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes e adaptações](../references/nx809j-qti-qmi-sensor-v2/SOURCE.md) · [Código](../drivers/qti-qmi-sensor-v2/) · [Auditoria](../validation/qti-qmi-sensor-v2-candidate.json) · [Funções](../validation/qti-qmi-sensor-v2-function-comparison.json) · [Seções](../validation/qti-qmi-sensor-v2-runtime-comparison.json) · [Emulação](../validation/qti-qmi-sensor-v2-emulation.json) · [Certificado](../certificates/coding-br-qti-qmi-sensor-v2.pem)

## English

**Offline comparison passed.** All 18/18 functions and 41/41 import CRCs match. Selected sections and relocations match after normalizing objects and allocation line numbers. The local PKCS#7 signature was verified.

The driver registers thermal sensors received over QMI. Ten simulated cases covered mode changes, cooling state reset and trend calculation inside and outside the hysteresis band.

The adaptation uses the prepared kernel's private thermal structures and per-trip lists. It removes the unsupported hysteresis callback and four trailing sensor names absent from the original table. Platform removal follows the target kernel signature. Sensor communication, physical cooling and kernel acceptance remain untested. The offline assessment predates the device trial.

[Sources and adaptations](../references/nx809j-qti-qmi-sensor-v2/SOURCE.md) · [Code](../drivers/qti-qmi-sensor-v2/) · [Audit](../validation/qti-qmi-sensor-v2-candidate.json) · [Functions](../validation/qti-qmi-sensor-v2-function-comparison.json) · [Sections](../validation/qti-qmi-sensor-v2-runtime-comparison.json) · [Emulation](../validation/qti-qmi-sensor-v2-emulation.json) · [Certificate](../certificates/coding-br-qti-qmi-sensor-v2.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_qmi_sensor_v2.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qti_qmi_sensor_v2.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
