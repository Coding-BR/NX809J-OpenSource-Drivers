# qbt_handler · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qbt_handler-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** 68/68 entradas de versão, 28/28 funções com bytes iguais e 0/0 exportações. As seções e relocações selecionadas coincidem após a normalização documentada. Seis verificações simuladas cobrem uma parte do comportamento.

A fonte pública LineageOS SM8750 recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento físico permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/lineage-sm8750-module-review/SOURCE.md) · [Código](../drivers/qbt_handler/) · [Auditoria](../validation/qbt_handler-candidate.json) · [Funções](../validation/qbt_handler-function-comparison.json) · [Seções](../validation/qbt_handler-runtime-comparison.json) · [Teste](../validation/qbt_handler-host-test.txt) · [Certificado](../certificates/coding-br-qbt_handler.pem).

## English

**Offline candidate.** 68/68 version entries, 28/28 matching function byte sequences and 0/0 exports. Selected sections and relocations match after documented normalization. Six simulated checks cover part of the behavior.

Public LineageOS SM8750 source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/lineage-sm8750-module-review/SOURCE.md) · [Code](../drivers/qbt_handler/) · [Audit](../validation/qbt_handler-candidate.json) · [Functions](../validation/qbt_handler-function-comparison.json) · [Sections](../validation/qbt_handler-runtime-comparison.json) · [Test](../validation/qbt_handler-host-test.txt) · [Certificate](../certificates/coding-br-qbt_handler.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qbt_handler.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh qbt_handler
~~~
