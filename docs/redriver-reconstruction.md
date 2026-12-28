# redriver · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](redriver-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O framework USB apresentou 8/8 entradas de versão, 10/10 funções com bytes iguais e 10/10 exportações. As seções e relocações selecionadas coincidem. Dezoito verificações simuladas exercitam os callbacks com ponteiros nulos, ausentes e presentes.

A fonte pública LineageOS SM8650 recebeu metadados Coding-BR. A variante SM8750 também foi compilada e apresentou os mesmos corpos de função, com exportações GPL diferentes das exportações do módulo original. A fonte SM8650 preservou a classe de exportação observada.

A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento físico permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes usadas](../references/lineage-sm8650-redriver/SOURCE.md) · [Variante comparada](../references/lineage-sm8750-redriver/SOURCE.md) · [Código](../drivers/redriver/) · [Auditoria](../validation/redriver-candidate.json) · [Funções](../validation/redriver-function-comparison.json) · [Seções](../validation/redriver-runtime-comparison.json) · [Teste](../validation/redriver-host-test.txt) · [Certificado](../certificates/coding-br-redriver.pem).

## English

**Offline candidate.** The USB framework matched 8/8 version entries, 10/10 function byte sequences and 10/10 exports. Selected sections and relocations match. Eighteen simulated checks exercise callbacks with null pointers, missing callbacks and present callbacks.

Public LineageOS SM8650 source received Coding-BR metadata. The SM8750 variant was also compiled and had the same function bodies, with GPL exports differing from the original module exports. SM8650 preserved the observed export class.

The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded on the phone.

[Sources used](../references/lineage-sm8650-redriver/SOURCE.md) · [Reviewed variant](../references/lineage-sm8750-redriver/SOURCE.md) · [Code](../drivers/redriver/) · [Audit](../validation/redriver-candidate.json) · [Functions](../validation/redriver-function-comparison.json) · [Sections](../validation/redriver-runtime-comparison.json) · [Test](../validation/redriver-host-test.txt) · [Certificate](../certificates/coding-br-redriver.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/redriver.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh redriver
~~~
