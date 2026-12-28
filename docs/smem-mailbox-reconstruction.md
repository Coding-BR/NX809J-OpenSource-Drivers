# smem-mailbox · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](smem-mailbox-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** 21/21 entradas de versão, 12/12 funções com bytes iguais e 4/4 exportações. As seções e relocações selecionadas coincidem após a normalização documentada. Seis verificações simuladas cobrem uma parte do comportamento.

A fonte pública LineageOS SM8750 recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento físico permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/lineage-sm8750-module-review/SOURCE.md) · [Código](../drivers/smem-mailbox/) · [Auditoria](../validation/smem-mailbox-candidate.json) · [Funções](../validation/smem-mailbox-function-comparison.json) · [Seções](../validation/smem-mailbox-runtime-comparison.json) · [Teste](../validation/smem-mailbox-host-test.txt) · [Certificado](../certificates/coding-br-smem-mailbox.pem).

## English

**Offline candidate.** 21/21 version entries, 12/12 matching function byte sequences and 4/4 exports. Selected sections and relocations match after documented normalization. Six simulated checks cover part of the behavior.

Public LineageOS SM8750 source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/lineage-sm8750-module-review/SOURCE.md) · [Code](../drivers/smem-mailbox/) · [Audit](../validation/smem-mailbox-candidate.json) · [Functions](../validation/smem-mailbox-function-comparison.json) · [Sections](../validation/smem-mailbox-runtime-comparison.json) · [Test](../validation/smem-mailbox-host-test.txt) · [Certificate](../certificates/coding-br-smem-mailbox.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/smem-mailbox.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh smem-mailbox
~~~
