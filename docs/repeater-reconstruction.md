# repeater · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](repeater-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O framework USB apresentou 18/18 entradas de versão, 8/8 funções com bytes iguais e 7/7 exportações. As seções e relocações selecionadas coincidem. Quatro verificações simuladas cobrem a liberação de referências.

A fonte pública LineageOS SM8650 recebeu metadados Coding-BR. A comparação com o binário NX809J orientou dois ajustes. O endpoint opcional ausente no original foi removido. A condição inicial de `usb_put_repeater` foi ajustada para corresponder às instruções originais. O cabeçalho acompanha a remoção do endpoint.

A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento físico permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/lineage-sm8650-repeater/SOURCE.md) · [Busca de variantes](../references/lineage-sm8650-repeater/search.json) · [Código](../drivers/repeater/) · [Auditoria](../validation/repeater-candidate.json) · [Funções](../validation/repeater-function-comparison.json) · [Seções](../validation/repeater-runtime-comparison.json) · [Teste](../validation/repeater-host-test.txt) · [Certificado](../certificates/coding-br-repeater.pem).

## English

**Offline candidate.** The USB framework matched 18/18 version entries, 8/8 function byte sequences and 7/7 exports. Selected sections and relocations match. Four simulated checks cover reference release.

Public LineageOS SM8650 source received Coding-BR metadata. Comparison with the NX809J binary guided two changes. The optional endpoint absent from the original was removed. The initial `usb_put_repeater` condition was adjusted to match the original instructions. The header reflects the endpoint removal.

The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/lineage-sm8650-repeater/SOURCE.md) · [Variant search](../references/lineage-sm8650-repeater/search.json) · [Code](../drivers/repeater/) · [Audit](../validation/repeater-candidate.json) · [Functions](../validation/repeater-function-comparison.json) · [Sections](../validation/repeater-runtime-comparison.json) · [Test](../validation/repeater-host-test.txt) · [Certificate](../certificates/coding-br-repeater.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/repeater.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh repeater
~~~
