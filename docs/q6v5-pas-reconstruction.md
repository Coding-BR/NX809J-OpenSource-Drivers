# qcom_q6v5_pas · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](q6v5-pas-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline com revisão de ABI pendente.** O módulo controla a inicialização e a parada de processadores remotos Qualcomm. A candidata coincidiu em 36/36 funções ELF, 142/142 CRCs importados e 1/1 CRC exportado. As dependências declaradas coincidem. A comparação de seções e relocações coincide após normalizar os números de linha de marcações de alocação e os nomes de símbolos BSS. A comparação estrita ainda difere. O prefixo de `vermagic` difere e não foi gerado BTF por falta de `vmlinux`.

A assinatura CMS local Coding-BR foi verificada e oito verificações simuladas do caminho de parada passaram. O certificado é local e não estabelece confiança pelo kernel do aparelho. Foram conferidos 31 CRCs de importação contra cinco binários originais de provedores. A atribuição dos demais a `qcom-scm`, `mdt_loader` e `smem` é inferida. A sondagem das declarações públicas coincidiu em 6/9 CRCs. `qcom_mdt_load_no_init`, `qcom_mdt_pas_init` e `qcom_scm_pas_metadata_release` divergem e exigem revisão. Os CRCs importados coincidem porque foram obtidos da tabela diagnóstica do original. A aceitação pelo kernel e o funcionamento no aparelho continuam sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline match with ABI review pending.** This module controls Qualcomm remote processor startup and shutdown. The candidate matched 36/36 ELF functions, 142/142 import CRCs and 1/1 export CRC. Declared dependencies match. Sections and relocations match after normalizing allocation tag line numbers and BSS symbol names. The strict comparison still differs. The `vermagic` prefix differs and BTF was not generated because `vmlinux` was unavailable.

The local Coding-BR CMS signature was verified and eight simulated shutdown checks passed. The local certificate does not establish trust by the device kernel. Thirty-one import CRCs were checked against five stock provider binaries. Ownership of the remaining imports is inferred for `qcom-scm`, `mdt_loader` and `smem`. Public declaration probes matched 6/9 CRCs. `qcom_mdt_load_no_init`, `qcom_mdt_pas_init` and `qcom_scm_pas_metadata_release` differ and need review. Import CRCs match because they came from the original diagnostic table. Kernel acceptance and device behavior remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-q6v5-pas/SOURCE.md) · [Código / Code](../drivers/q6v5-pas-reconstructed/) · [Auditoria / Audit](../validation/q6v5-pas-candidate.json) · [Funções / Functions](../validation/q6v5-pas-functions.json) · [Seções / Sections](../validation/q6v5-pas-runtime.json) · [CRCs](../validation/q6v5-pas-versions.json) · [Sondagem / Probe](../validation/q6v5-pas-provider-type-probe.json) · [Certificado / Certificate](../certificates/coding-br-q6v5-pas.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_q6v5_pas.ko PROVIDERS=/path/stock-modules \
OUT=/tmp/q6v5-pas-review TEST_PYTHON=python3 bash tools/build_q6v5_pas.sh

KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_q6v5_pas.ko OUT=/tmp/q6v5-pas-type-review \
bash tools/build_q6v5_pas_type_probe.sh
~~~

Use novas pastas sem espaços ou parênteses. A compilação gera uma candidata sem assinatura. Nunca carregue a sondagem de tipos. / Use new directories without spaces or parentheses. The build produces an unsigned candidate. Never load the type probe.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-q6v5-pas-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
