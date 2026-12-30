# BAM DMA · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](bam_dma-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline em revisão.** A base OnePlus correspondeu anteriormente em 33/33 funções. Na revisão atual, cinco chamadas de gerenciamento de energia foram alteradas para liberar a referência quando a retomada falha. A documentação do Linux explica a diferença. O candidato atual mantém 82/82 CRCs de importação e as dependências declaradas, mas apenas 15/33 funções têm bytes idênticos na comparação bruta. A comparação normalizada do módulo diverge. A versão anterior assinada permanece registrada separadamente.

A emulação ARM64 comparou 5.088 casos com serviços de energia, registradores, logs e travas simulados. Em 2.112 casos de falha, o candidato evitou o incremento retido no original. Não houve diferenças inesperadas nesses casos. A emulação cobre pausa, retomada, configuração, falhas de liberação e início, e interrupção sem canais. Liberação e início bem-sucedidos com descritores pendentes, concorrência e transferências físicas permanecem sem teste.

Dois builds limpos produziram o mesmo SHA-256. O candidato novo não foi assinado nem carregado. A aceitação pelo kernel e a operação no aparelho seguem sem validação. Nenhuma partição foi gravada.

## English

**Offline candidate under review.** The OnePlus baseline previously matched 33/33 functions. The current revision changes five runtime PM calls to balance the usage reference on failed resumes. Linux documentation describes the difference. The current candidate retains 82/82 import CRCs and declared dependencies, but only 15/33 functions match in the raw comparison. Normalized module comparison differs. The earlier signed version remains recorded separately.

ARM64 emulation compared 5,088 cases with mocked power management, registers, logging and locks. In 2,112 failure cases the candidate avoided the reference retained by the original. No unexpected differences were found in these cases. Coverage includes pause, resume, configuration, failed free and start, and interrupts without channels. Successful free and start with pending descriptors, concurrency and physical transfers remain untested.

Two clean builds produced the same SHA-256. The new candidate was not signed or loaded. Kernel acceptance and device operation remain unvalidated. No partitions were written.

[Fontes / Sources](../references/nx809j-bam-dma/SOURCE.md) · [Código / Code](../drivers/bam_dma/) · [Funções / Functions](../validation/bam-dma-offline-functions.json) · [CRCs](../validation/bam-dma-offline-versions.json) · [Emulação / Emulation](../validation/bam-dma-offline-arm64.json) · [Revisão / Review](../validation/bam-dma-offline-review.json) · [Registro anterior / Earlier record](../validation/bam_dma-candidate.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/bam_dma.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_bam_dma.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools, Unicorn e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools, Unicorn and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-bam_dma-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.

## Tentativa estrita adicional / Additional strict attempt

A compilação passou e os CRCs de importação coincidiram. Apenas 15/33 funções coincidiram em bytes brutos e as seções normalizadas divergiram. A adaptação existente de gerenciamento de energia foi preservada. Sem instalação. / The build passed, with 15/33 raw function matches. Normalized sections differ. The existing runtime power adaptation remains. No installation.

[Diagnóstico](../validation/bam-dma-strict-attempt.json) · [Comparações](../validation/bam-dma-strict-attempt/) · [Fontes](../references/nx809j-bam-dma-source-abi/evidence.json)
