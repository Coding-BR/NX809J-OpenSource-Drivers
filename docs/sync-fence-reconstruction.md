# sync_fence · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](sync-fence-device-trial.md)

## Português

**Candidato offline.** O módulo de sincronização especulativa Qualcomm apresentou 55/55 entradas de versão, 8/8 funções com bytes iguais e 1/1 exportações. As seções e relocações selecionadas coincidem. A espera por vínculo foi simulada com entradas inválidas, vínculo existente e timeout.

A fonte do fornecedor recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento no hardware permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/coding-br-sync-fence/SOURCE.md) · [Código](../drivers/sync_fence/) · [Auditoria](../validation/sync-fence-candidate.json) · [Funções](../validation/sync-fence-function-comparison.json) · [Seções](../validation/sync-fence-runtime-comparison.json) · [Teste](../validation/sync-fence-host-test.txt) · [Certificado](../certificates/coding-br-sync-fence.pem).

## English

**Offline candidate.** The Qualcomm speculative synchronization matched 55/55 version entries, 8/8 function byte sequences and 1/1 exports. Selected sections and relocations match. Binding waits were simulated with invalid input, an existing binding and a timeout.

Vendor source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and hardware behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/coding-br-sync-fence/SOURCE.md) · [Code](../drivers/sync_fence/) · [Audit](../validation/sync-fence-candidate.json) · [Functions](../validation/sync-fence-function-comparison.json) · [Sections](../validation/sync-fence-runtime-comparison.json) · [Test](../validation/sync-fence-host-test.txt) · [Certificate](../certificates/coding-br-sync-fence.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/sync_fence.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh sync_fence
~~~
