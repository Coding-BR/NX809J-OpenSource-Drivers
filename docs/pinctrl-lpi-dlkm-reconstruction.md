# pinctrl_lpi_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](pinctrl_lpi_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte do pacote NX809J reproduziu 49/49 CRCs, 30/30 funções e 0/0 exportações. As seções e relocações comparadas coincidem. Controle de pinos LPI de áudio. A compilação usou os cabeçalhos internos de pinctrl e habilitou o gerenciador digital CDC.

Foram realizadas 29 verificações simuladas de força de acionamento. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-pinctrl-lpi/SOURCE.md) · [Código](../drivers/pinctrl_lpi_dlkm/) · [Auditoria](../validation/pinctrl_lpi_dlkm-candidate.json) · [Funções](../validation/pinctrl_lpi_dlkm-function-comparison.json) · [Seções](../validation/pinctrl_lpi_dlkm-runtime-comparison.json) · [Teste](../validation/pinctrl_lpi_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-pinctrl_lpi_dlkm.pem).

## English

**Offline candidate.** NX809J package source reproduced 49/49 CRCs, 30/30 functions and 0/0 exports. Compared sections and relocations match. Audio LPI pin control. The build used the kernel pinctrl headers and enabled the digital CDC resource manager.

The host ran 29 simulated drive strength checks. The local Coding-BR PKCS#7 signature was verified. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and device behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-pinctrl-lpi/SOURCE.md) · [Code](../drivers/pinctrl_lpi_dlkm/) · [Audit](../validation/pinctrl_lpi_dlkm-candidate.json) · [Functions](../validation/pinctrl_lpi_dlkm-function-comparison.json) · [Sections](../validation/pinctrl_lpi_dlkm-runtime-comparison.json) · [Test](../validation/pinctrl_lpi_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-pinctrl_lpi_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/pinctrl_lpi_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh pinctrl_lpi_dlkm
~~~
