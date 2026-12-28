# swr_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](swr-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo SoundWire apresentou 42/42 entradas de versão, 44/44 funções com bytes iguais e 30/30 exportações. As seções e relocações selecionadas coincidem após normalização. O mapa associa símbolos gerados pelo compilador. Oito verificações simuladas cobrem o encaminhamento de operações.

O Kbuild do fornecedor inclui um cabeçalho privado de regmap. A compilação inicial com esse cabeçalho apresentou CRCs diferentes em duas exportações. O candidato usa os tipos opacos da API pública, que não exigem esse cabeçalho. As funções e os CRCs das exportações coincidiram na compilação independente.

A fonte recebeu metadados Coding-BR e a assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento no hardware permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/coding-br-swr/SOURCE.md) · [Código](../drivers/swr_dlkm/) · [Auditoria](../validation/swr-dlkm-candidate.json) · [Funções](../validation/swr-dlkm-function-comparison.json) · [Seções](../validation/swr-dlkm-runtime-comparison.json) · [Teste](../validation/swr-dlkm-host-test.txt) · [Certificado](../certificates/coding-br-swr-dlkm.pem).

## English

**Offline candidate.** The SoundWire module matched 42/42 version entries, 44/44 function byte sequences and 30/30 exports. Selected sections and relocations match after normalization. The map associates compiler-generated symbols. Eight simulated checks cover operation dispatch.

The vendor Kbuild includes a private regmap header. The initial build with it produced different CRCs for two exports. The candidate uses public opaque API types, which do not require that header. Functions and export CRCs matched in the independent build.

The source received Coding-BR metadata and the local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and hardware behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/coding-br-swr/SOURCE.md) · [Code](../drivers/swr_dlkm/) · [Audit](../validation/swr-dlkm-candidate.json) · [Functions](../validation/swr-dlkm-function-comparison.json) · [Sections](../validation/swr-dlkm-runtime-comparison.json) · [Test](../validation/swr-dlkm-host-test.txt) · [Certificate](../certificates/coding-br-swr-dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/swr_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh swr_dlkm
~~~
