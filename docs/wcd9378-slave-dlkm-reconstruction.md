# wcd9378_slave_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](wcd9378_slave_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A comparação encontrou 30/30 entradas de versão e 11/11 funções com bytes iguais. As seções e relocações selecionadas coincidem. O módulo original não possui exportações. Os testes simulados cobrem limites de endereços legíveis no SoundWire.

A fonte pública SM8850 recebeu metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento físico permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/nx809j-codec-source-review/SOURCE.md) · [Código](../drivers/wcd9378_slave_dlkm/) · [Auditoria](../validation/wcd9378_slave_dlkm-candidate.json) · [Funções](../validation/wcd9378_slave_dlkm-function-comparison.json) · [Seções](../validation/wcd9378_slave_dlkm-runtime-comparison.json) · [Teste](../validation/wcd9378_slave_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-wcd9378_slave_dlkm.pem).

## English

**Offline candidate.** Comparison found 30/30 version entries and 11/11 matching function byte sequences. Selected sections and relocations match. The original module has no exports. Simulated tests cover readable SoundWire address boundaries.

Public SM8850 source received Coding-BR metadata. The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/nx809j-codec-source-review/SOURCE.md) · [Code](../drivers/wcd9378_slave_dlkm/) · [Audit](../validation/wcd9378_slave_dlkm-candidate.json) · [Functions](../validation/wcd9378_slave_dlkm-function-comparison.json) · [Sections](../validation/wcd9378_slave_dlkm-runtime-comparison.json) · [Test](../validation/wcd9378_slave_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-wcd9378_slave_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/wcd9378_slave_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh wcd9378_slave_dlkm
~~~
