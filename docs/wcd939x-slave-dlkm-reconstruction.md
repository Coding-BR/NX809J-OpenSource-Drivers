# wcd939x_slave_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](wcd939x-slave-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo de interface subordinada WCD939x apresentou 29/29 entradas de versão, 14/14 funções com bytes iguais e 1/1 exportações. As seções e relocações selecionadas coincidem. O registro de notificação foi simulado com e sem dados do dispositivo.

A fonte do fornecedor recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento no hardware permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/coding-br-wcd939x-slave/SOURCE.md) · [Código](../drivers/wcd939x_slave_dlkm/) · [Auditoria](../validation/wcd939x-slave-dlkm-candidate.json) · [Funções](../validation/wcd939x-slave-dlkm-function-comparison.json) · [Seções](../validation/wcd939x-slave-dlkm-runtime-comparison.json) · [Teste](../validation/wcd939x-slave-dlkm-host-test.txt) · [Certificado](../certificates/coding-br-wcd939x-slave-dlkm.pem).

## English

**Offline candidate.** The WCD939x slave interface matched 29/29 version entries, 14/14 function byte sequences and 1/1 exports. Selected sections and relocations match. Notification registration was simulated with and without device data.

Vendor source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and hardware behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/coding-br-wcd939x-slave/SOURCE.md) · [Code](../drivers/wcd939x_slave_dlkm/) · [Audit](../validation/wcd939x-slave-dlkm-candidate.json) · [Functions](../validation/wcd939x-slave-dlkm-function-comparison.json) · [Sections](../validation/wcd939x-slave-dlkm-runtime-comparison.json) · [Test](../validation/wcd939x-slave-dlkm-host-test.txt) · [Certificate](../certificates/coding-br-wcd939x-slave-dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/wcd939x_slave_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh wcd939x_slave_dlkm
~~~
