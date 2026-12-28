# ddr_cdev · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](ddr-cdev-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 7/7 funções e os 12/12 CRCs de importação coincidem. As seções e relocações comparadas coincidem. Não há exportações. A assinatura PKCS#7 local foi verificada. Sete cenários emulados cobriram consulta de estados, limites, estado repetido e sucesso ou falha da solicitação de largura de banda.

O driver solicita limites de largura de banda ao interconnect para aplicar estados de resfriamento da DDR. A falha na solicitação preserva o estado anterior. O prefixo de versão de `vermagic` difere. A aceitação pelo kernel e a resposta física da memória continuam sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-ddr-cdev/SOURCE.md) · [Código](../drivers/ddr_cdev/) · [Auditoria](../validation/ddr-cdev-candidate.json) · [Funções](../validation/ddr-cdev-function-comparison.json) · [Seções](../validation/ddr-cdev-runtime-comparison.json) · [Emulação](../validation/ddr-cdev-emulation.json) · [Certificado](../certificates/coding-br-ddr-cdev.pem)

## English

**Offline comparison passed.** All 7/7 functions and 12/12 import CRCs match. Compared sections and relocations match. There are no exports. The local PKCS#7 signature was verified. Seven emulated cases covered state queries, bounds, repeated state and successful or failed bandwidth requests.

The driver requests interconnect bandwidth limits to apply DDR cooling states. A failed request preserves the previous state. The `vermagic` release prefix differs. Kernel acceptance and physical memory response remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-ddr-cdev/SOURCE.md) · [Code](../drivers/ddr_cdev/) · [Audit](../validation/ddr-cdev-candidate.json) · [Functions](../validation/ddr-cdev-function-comparison.json) · [Sections](../validation/ddr-cdev-runtime-comparison.json) · [Emulation](../validation/ddr-cdev-emulation.json) · [Certificate](../certificates/coding-br-ddr-cdev.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/ddr_cdev.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_ddr_cdev.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
