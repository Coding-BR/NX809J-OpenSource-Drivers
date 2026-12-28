# mhi_dev_satellite · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](mhi-dev-satellite-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 11/11 funções e os 51/51 CRCs de importação coincidem. As seções e relocações comparadas coincidem após normalização dos objetos de dados e das linhas de alocação. A assinatura PKCS#7 local foi verificada.

O driver liga dispositivos MHI satélite ao transporte RPMsg e agenda tratamento de erro fatal. Sete cenários simulados verificaram o callback de estado, incluindo a transição de execução para erro fatal e o agendamento de trabalho. O ensaio não cobre tráfego real, DMA ou concorrência.

O candidato usa o tratamento de conclusão do Peridot e offsets de controlador inferidos das instruções originais. Os campos externos não utilizados continuam sem verificação independente. O unmap DMA adicional do Peridot foi excluído. Não houve instalação, carregamento nem teste de aceitação pelo kernel ou pelo hardware.

[Fontes e limites](../references/nx809j-mhi-dev-satellite/SOURCE.md) · [Código](../drivers/mhi-dev-satellite/) · [Auditoria](../validation/mhi-dev-satellite-candidate.json) · [Funções](../validation/mhi-dev-satellite-function-comparison.json) · [Seções](../validation/mhi-dev-satellite-runtime-comparison.json) · [Emulação](../validation/mhi-dev-satellite-emulation.json) · [Certificado](../certificates/coding-br-mhi-dev-satellite.pem)

## English

**Offline comparison passed.** All 11/11 functions and 51/51 import CRCs match. Compared sections and relocations match after normalizing data objects and allocation line numbers. The local PKCS#7 signature was verified.

The driver connects MHI satellite devices to RPMsg and schedules fatal error handling. Seven simulated state callback cases covered the running-to-fatal transition and work scheduling. Real traffic, DMA and concurrency were not tested.

The candidate uses Peridot completion handling and controller offsets inferred from the original instructions. Unused external fields remain independently unverified. The extra Peridot DMA unmap was excluded. No installation, loading, kernel acceptance or hardware testing took place.

[Sources and limits](../references/nx809j-mhi-dev-satellite/SOURCE.md) · [Code](../drivers/mhi-dev-satellite/) · [Audit](../validation/mhi-dev-satellite-candidate.json) · [Functions](../validation/mhi-dev-satellite-function-comparison.json) · [Sections](../validation/mhi-dev-satellite-runtime-comparison.json) · [Emulation](../validation/mhi-dev-satellite-emulation.json) · [Certificate](../certificates/coding-br-mhi-dev-satellite.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/mhi_dev_satellite.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_mhi_dev_satellite.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
