# mhi_dev_uci · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](mhi-dev-uci-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 15/15 funções e os 52/52 CRCs de importação coincidem. As seções e relocações comparadas coincidem após normalização. A assinatura PKCS#7 local foi verificada.

O driver expõe canais MHI como dispositivos de caracteres. Doze cenários simulados cobriram consulta de estado de terminal, encaminhamento de ioctl, erros, disponibilidade de leitura e escrita e mudança de DTR. Os testes de transferência completa e de hardware permanecem pendentes.

O candidato usa o cabeçalho MHI do fornecedor, com os campos observados nas instruções comparadas. A compilação usa uma tabela diagnóstica de símbolos. A aceitação pelo kernel e a comunicação com o modem não foram testadas. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-mhi-dev-uci/SOURCE.md) · [Código](../drivers/mhi-dev-uci/) · [Auditoria](../validation/mhi-dev-uci-candidate.json) · [Funções](../validation/mhi-dev-uci-function-comparison.json) · [Seções](../validation/mhi-dev-uci-runtime-comparison.json) · [Emulação](../validation/mhi-dev-uci-emulation.json) · [Certificado](../certificates/coding-br-mhi-dev-uci.pem)

## English

**Offline comparison passed.** All 15/15 functions and 52/52 import CRCs match. Compared sections and relocations match after normalization. The local PKCS#7 signature was verified.

The driver exposes MHI channels as character devices. Twelve simulated cases covered terminal state queries, ioctl forwarding, errors, read and write readiness and DTR changes. Full transfers and hardware testing remain pending.

The candidate uses the vendor MHI header for fields observed in the compared instructions. The build uses a diagnostic symbol table. Kernel acceptance and modem communication were not tested. The offline assessment predates the device trial.

[Sources](../references/nx809j-mhi-dev-uci/SOURCE.md) · [Code](../drivers/mhi-dev-uci/) · [Audit](../validation/mhi-dev-uci-candidate.json) · [Functions](../validation/mhi-dev-uci-function-comparison.json) · [Sections](../validation/mhi-dev-uci-runtime-comparison.json) · [Emulation](../validation/mhi-dev-uci-emulation.json) · [Certificate](../certificates/coding-br-mhi-dev-uci.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/mhi_dev_uci.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_mhi_dev_uci.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
