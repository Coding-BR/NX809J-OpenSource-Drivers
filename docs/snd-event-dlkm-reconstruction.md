# snd_event_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](snd-event-dlkm-device-trial.md)

## Português

**Candidato offline.** O módulo de framework de eventos de áudio apresentou 13/13 entradas de versão, 8/8 funções com bytes iguais e 6/6 exportações. As seções e relocações selecionadas coincidem. A busca de clientes foi simulada com lista vazia, cliente sem operações e cliente válido.

A fonte do fornecedor recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento no hardware permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/coding-br-snd-event/SOURCE.md) · [Código](../drivers/snd_event_dlkm/) · [Auditoria](../validation/snd-event-dlkm-candidate.json) · [Funções](../validation/snd-event-dlkm-function-comparison.json) · [Seções](../validation/snd-event-dlkm-runtime-comparison.json) · [Teste](../validation/snd-event-dlkm-host-test.txt) · [Certificado](../certificates/coding-br-snd-event-dlkm.pem).

## English

**Offline candidate.** The sound event framework matched 13/13 version entries, 8/8 function byte sequences and 6/6 exports. Selected sections and relocations match. Client lookup was simulated with an empty list, missing operations and a valid client.

Vendor source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and hardware behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/coding-br-snd-event/SOURCE.md) · [Code](../drivers/snd_event_dlkm/) · [Audit](../validation/snd-event-dlkm-candidate.json) · [Functions](../validation/snd-event-dlkm-function-comparison.json) · [Sections](../validation/snd-event-dlkm-runtime-comparison.json) · [Test](../validation/snd-event-dlkm-host-test.txt) · [Certificate](../certificates/coding-br-snd-event-dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/snd_event_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh snd_event_dlkm
~~~
