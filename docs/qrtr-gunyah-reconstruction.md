# qrtr-gunyah · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qrtr-gunyah-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

> **Revisão offline posterior / Later offline review** — [Cadeia de provedores recompilados](qrtr-gunyah-source-link.md) compara todos os CRCs de importação com fontes locais. / The [source-linked review](qrtr-gunyah-source-link.md) compares all imports using locally built providers.

## Português

**Correspondência offline com revisão dos provedores pendente.** O módulo transporta pacotes QRTR por uma fila compartilhada com Gunyah e usa campainhas para notificação.

A candidata ARM64 coincidiu em 12/12 funções ELF, 58/58 CRCs importados, dependências declaradas e seções e relocações comparadas. Não há exportações. A adaptação da base pública Realme incluiu a assinatura de remoção do kernel 6.12, a remoção do notificador nos caminhos de erro e a prioridade observada na desmontagem. Passaram 544.320 verificações simuladas das funções reais de leitura, escrita e avanço da fila. A assinatura CMS local Coding-BR foi verificada.

Os CRCs importados vieram da tabela diagnóstica do original. A atribuição aos provedores foi inferida das dependências declaradas. A sondagem independente reproduziu 11/15 CRCs externos examinados. Permanecem diferentes `gh_dbl_send` e as três funções de endpoint QRTR. Os binários dos provedores não estão na coleta. O prefixo de `vermagic` difere e BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e a comunicação entre máquinas virtuais seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline match with provider review pending.** The module transports QRTR packets over a Gunyah shared FIFO and uses doorbells for notifications.

The ARM64 candidate matched 12/12 ELF functions, 58/58 import CRCs, declared dependencies and the compared sections and relocations. It has no exports. The public Realme source was adapted for the 6.12 remove callback, notifier cleanup on error paths and the priority observed in disassembly. The actual FIFO read, write and advance functions passed 544,320 simulated checks. The local Coding-BR CMS signature was verified.

Import CRCs came from the original diagnostic table. Provider ownership was inferred from the declared dependencies. An independent probe reproduced 11/15 examined external CRCs. `gh_dbl_send` and three QRTR endpoint functions still differ. Provider binaries are absent from the capture. The `vermagic` prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and inter-VM communication remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-qrtr-gunyah/SOURCE.md) · [Código / Code](../drivers/qrtr-gunyah-reconstructed/) · [Auditoria / Audit](../validation/qrtr-gunyah-candidate.json) · [Funções / Functions](../validation/qrtr-gunyah-functions.json) · [Seções / Sections](../validation/qrtr-gunyah-runtime.json) · [CRCs](../validation/qrtr-gunyah-versions.json) · [Sondagem / Probe](../validation/qrtr-gunyah-provider-type-probe.json) · [Certificado / Certificate](../certificates/coding-br-qrtr-gunyah.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qrtr-gunyah.ko OUT=/tmp/qrtr-gunyah-review TEST_PYTHON=python3 \
bash tools/build_qrtr_gunyah.sh

KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qrtr-gunyah.ko OUT=/tmp/qrtr-gunyah-type-review \
bash tools/build_qrtr_gunyah_type_probe.sh
~~~

Use pastas novas sem espaços ou parênteses. A compilação gera uma candidata sem assinatura. Nunca carregue a sondagem de tipos. / Use new directories without spaces or parentheses. The build produces an unsigned candidate. Never load the type probe.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qrtr-gunyah-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
