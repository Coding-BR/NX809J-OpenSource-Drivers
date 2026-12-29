# coresight-tmc · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](coresight-tmc-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada. O módulo não foi instalado.** O CoreSight TMC coleta e gerencia buffers de rastreamento de hardware, incluindo os modos ETF e ETR.

A composição recuperada usa cinco objetos C. A espera do contador foi ajustada para o evento interrompível observado no original. A redução do contador também segue o código observado. O cabeçalho público CoreSight da árvore Qualcomm foi incluído explicitamente para reproduzir os tipos exportados.

As 112 funções coincidem em bytes brutos. Os 141 CRCs de importação e os 11 de exportação coincidem. A comparação normalizada também aprovou as relocações, os dados, as alternativas ARM64, os prefixos KCFI e as tabelas de desenrolamento. Quinze valores de layout foram conferidos. Nome, licença, aliases e vermagic coincidem. A ordem das dependências difere, com o mesmo conjunto.

Duas compilações limpas produziram o mesmo SHA-256. O provedor `qcom_iommu_util` foi inferido dos metadados do original. O binário desse provedor não estava disponível para confirmação direta. O BTF ficou ausente por falta de vmlinux. A candidata está sem assinatura. Não houve carregamento, teste físico ou validação de concorrência no aparelho.

## English

**Offline comparison passed. The module was not installed.** CoreSight TMC manages hardware trace buffers, including ETF and ETR modes.

The recovered build uses five C objects. The counter wait and decrement follow the behavior observed in the stock module. The Qualcomm CoreSight public header is explicitly included to reproduce the exported types.

All 112 raw functions, 141 import CRCs and 11 export CRCs match. Normalized checks also passed for relocations, data, ARM64 alternatives, KCFI prefixes and unwind tables. Fifteen layout values were checked. Name, license, aliases and vermagic match. Dependency order differs while the set is identical.

Two clean builds produced the same SHA-256. Ownership of `qcom_iommu_util` was inferred from stock metadata. Its provider binary was unavailable for direct confirmation. BTF was unavailable without vmlinux. The candidate is unsigned. Loading, physical operation and concurrency remain untested.

## Fontes e resultados / Sources and results

[Fontes / Sources](../references/nx809j-coresight-tmc/SOURCE.md) · [Código / Code](../drivers/coresight_tmc/) · [Revisão / Review](../validation/coresight-tmc-offline-review.json) · [Runtime](../validation/coresight-tmc-offline-runtime.json) · [CRCs](../validation/coresight-tmc-offline-versions.json) · [Layout](../validation/coresight-tmc-offline-layout.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
SYMVERS=/path/diagnostic.symvers STOCK=/path/coresight-tmc.ko \
PROVIDERS=/path/extracted-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_coresight_tmc.sh
~~~

Requer Clang Android 19 r536225, build ARM64 preparado, pyelftools, kmod e os módulos provedores extraídos. / Requires Android Clang 19 r536225, a prepared ARM64 build, pyelftools, kmod and extracted provider modules.

## Candidato assinado / Signed candidate

[Avaliação assinada / Signed assessment](../validation/coresight-tmc-candidate.json) · [Comparação normalizada / Normalized comparison](../validation/coresight-tmc-signed-runtime.json) · [Certificado / Certificate](../certificates/coding-br-coresight-tmc-trial.pem).
