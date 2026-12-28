# qti-ocp-notifier · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-ocp-notifier-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 8/8 funções e os 23/23 CRCs de importação coincidem. As seções e relocações comparadas coincidem. Não há exportações. A assinatura PKCS#7 local foi verificada.

O driver lê registros NVMEM de sobrecorrente e alarme, identifica o regulador e emite notificações. Dezoito cenários simulados cobriram decodificação, limites, erros, consulta de regulador, notificações e remoção. A função de probe foi comparada por bytes, sem teste de hardware.

O código acessa estruturas internas do framework de reguladores. Os acessos compilados coincidem com o módulo original. A integração com o kernel e a resposta física a falhas de alimentação continuam sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-qti-ocp-notifier/SOURCE.md) · [Código](../drivers/qti-ocp-notifier/) · [Auditoria](../validation/qti-ocp-notifier-candidate.json) · [Funções](../validation/qti-ocp-notifier-function-comparison.json) · [Seções](../validation/qti-ocp-notifier-runtime-comparison.json) · [Emulação](../validation/qti-ocp-notifier-emulation.json) · [Certificado](../certificates/coding-br-qti-ocp-notifier.pem)

## English

**Offline comparison passed.** All 8/8 functions and 23/23 import CRCs match. Compared sections and relocations match. There are no exports. The local PKCS#7 signature was verified.

The driver reads NVMEM overcurrent and alarm records, identifies regulators and sends notifications. Eighteen simulated cases covered decoding, bounds, errors, regulator lookup, notifications and removal. Probe function bytes were compared without hardware testing.

The code accesses internal regulator framework structures. The compiled accesses match the original module. Kernel integration and physical response to power faults remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-qti-ocp-notifier/SOURCE.md) · [Code](../drivers/qti-ocp-notifier/) · [Audit](../validation/qti-ocp-notifier-candidate.json) · [Functions](../validation/qti-ocp-notifier-function-comparison.json) · [Sections](../validation/qti-ocp-notifier-runtime-comparison.json) · [Emulation](../validation/qti-ocp-notifier-emulation.json) · [Certificate](../certificates/coding-br-qti-ocp-notifier.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti-ocp-notifier.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qti_ocp_notifier.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
