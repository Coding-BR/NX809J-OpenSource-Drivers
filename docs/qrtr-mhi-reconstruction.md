# qrtr-mhi · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qrtr-mhi-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 9/9 funções e os 25/25 CRCs de importação coincidem. As seções e relocações comparadas coincidem após normalização. Não há exportações. A assinatura PKCS#7 local foi verificada.

O driver transporta pacotes QRTR pelo MHI. Treze cenários emulados cobriram envio, repetição após fila cheia, interrupção, falha de linearização, recepção, conclusão, remoção e callbacks de suspensão.

A posição de reinicialização da conclusão na repetição foi preservada para corresponder ao binário original. Uma conclusão concorrente nesse intervalo pode ser perdida. O comportamento requer revisão e teste concorrente antes de uso real. O teste não executou o probe com hardware nem verificou aceitação pelo kernel. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-qrtr-mhi/SOURCE.md) · [Código](../drivers/qrtr-mhi/) · [Auditoria](../validation/qrtr-mhi-candidate.json) · [Funções](../validation/qrtr-mhi-function-comparison.json) · [Seções](../validation/qrtr-mhi-runtime-comparison.json) · [Emulação](../validation/qrtr-mhi-emulation.json) · [Certificado](../certificates/coding-br-qrtr-mhi.pem)

## English

**Offline comparison passed.** All 9/9 functions and 25/25 import CRCs match. Compared sections and relocations match after normalization. There are no exports. The local PKCS#7 signature was verified.

The driver transports QRTR packets over MHI. Thirteen emulated cases covered sending, retry after a full queue, interruption, linearization failure, reception, completion, removal and sleep callbacks.

The retry completion reset placement was preserved to match the stock binary. A concurrent completion in that interval could be lost. Review and concurrency testing are needed before real use. Hardware probe and kernel acceptance were not tested. The offline assessment predates the device trial.

[Sources](../references/nx809j-qrtr-mhi/SOURCE.md) · [Code](../drivers/qrtr-mhi/) · [Audit](../validation/qrtr-mhi-candidate.json) · [Functions](../validation/qrtr-mhi-function-comparison.json) · [Sections](../validation/qrtr-mhi-runtime-comparison.json) · [Emulation](../validation/qrtr-mhi-emulation.json) · [Certificate](../certificates/coding-br-qrtr-mhi.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qrtr-mhi.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qrtr_mhi.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
