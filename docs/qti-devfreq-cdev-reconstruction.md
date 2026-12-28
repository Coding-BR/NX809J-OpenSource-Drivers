# qti_devfreq_cdev · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-devfreq-cdev-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 7/7 funções e os 18/18 CRCs de importação coincidem. As seções e relocações comparadas coincidem. Não há exportações. A assinatura PKCS#7 local foi verificada. Dezesseis cenários emulados cobriram registro, falhas de alocação, vínculo, OPP, QoS, consulta e alteração de estados.

O driver converte estados de resfriamento em limites de frequência do dispositivo associado. O prefixo de versão de `vermagic` difere. A aceitação pelo kernel e a resposta térmica física continuam sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-qti-devfreq-cdev/SOURCE.md) · [Código](../drivers/qti_devfreq_cdev/) · [Auditoria](../validation/qti-devfreq-cdev-candidate.json) · [Funções](../validation/qti-devfreq-cdev-function-comparison.json) · [Seções](../validation/qti-devfreq-cdev-runtime-comparison.json) · [Emulação](../validation/qti-devfreq-cdev-emulation.json) · [Certificado](../certificates/coding-br-qti-devfreq-cdev.pem)

## English

**Offline comparison passed.** All 7/7 functions and 18/18 import CRCs match. Compared sections and relocations match. There are no exports. The local PKCS#7 signature was verified. Sixteen emulated cases covered registration, allocation failures, device linking, OPP, QoS, state queries and changes.

The driver translates cooling states into frequency limits for the associated device. The `vermagic` release prefix differs. Kernel acceptance and physical thermal response remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-qti-devfreq-cdev/SOURCE.md) · [Code](../drivers/qti_devfreq_cdev/) · [Audit](../validation/qti-devfreq-cdev-candidate.json) · [Functions](../validation/qti-devfreq-cdev-function-comparison.json) · [Sections](../validation/qti-devfreq-cdev-runtime-comparison.json) · [Emulation](../validation/qti-devfreq-cdev-emulation.json) · [Certificate](../certificates/coding-br-qti-devfreq-cdev.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_devfreq_cdev.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qti_devfreq_cdev.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
