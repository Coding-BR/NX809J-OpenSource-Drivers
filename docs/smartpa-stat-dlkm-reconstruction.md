# smartpa_stat_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](smartpa-stat-dlkm-device-trial.md) · [Pré-verificação / Image preflight](smartpa-stat-dlkm-image-preflight.md)

## Português

**Candidato offline.** O módulo de relatório de estado SmartPA apresentou 9/9 entradas de versão, 6/6 funções com bytes iguais e 2/2 exportações. As seções e relocações selecionadas coincidem. A saída de estado foi simulada antes e depois das atualizações dos contadores.

A fonte do fornecedor recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. O [ensaio posterior](smartpa-stat-dlkm-device-trial.md) confirmou boot, identidade e status. A saída física de áudio permanece sem teste.

[Fontes](../references/coding-br-smartpa-stat/SOURCE.md) · [Código](../drivers/smartpa_stat_dlkm/) · [Auditoria](../validation/smartpa-stat-dlkm-candidate.json) · [Funções](../validation/smartpa-stat-dlkm-function-comparison.json) · [Seções](../validation/smartpa-stat-dlkm-runtime-comparison.json) · [Teste](../validation/smartpa-stat-dlkm-host-test.txt) · [Certificado](../certificates/coding-br-smartpa-stat-dlkm.pem).

## English

**Offline candidate.** The SmartPA status reporting matched 9/9 version entries, 6/6 function byte sequences and 2/2 exports. Selected sections and relocations match. Status output was simulated before and after counter updates.

Vendor source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. The [subsequent trial](smartpa-stat-dlkm-device-trial.md) confirmed boot, identity and status. Physical audio output remains untested.

[Sources](../references/coding-br-smartpa-stat/SOURCE.md) · [Code](../drivers/smartpa_stat_dlkm/) · [Audit](../validation/smartpa-stat-dlkm-candidate.json) · [Functions](../validation/smartpa-stat-dlkm-function-comparison.json) · [Sections](../validation/smartpa-stat-dlkm-runtime-comparison.json) · [Test](../validation/smartpa-stat-dlkm-host-test.txt) · [Certificate](../certificates/coding-br-smartpa-stat-dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/smartpa_stat_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh smartpa_stat_dlkm
~~~
