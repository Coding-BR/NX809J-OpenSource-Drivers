# SYNX · ligação offline com provedores de fonte / Offline source-backed link

## Português

A [candidata existente](../drivers/synx-driver/) foi recompilada com as opções de hardware fence, remoteproc e dados globais extensíveis. Os [arquivos e revisões de origem](../references/nx809j-synx-driver/sources.json) mantêm os hashes locais e as alterações. A opção de dados globais extensíveis elevou a comparação bruta de 144 para 157 funções coincidentes.

O [módulo ligado](../validation/synx-source-linked-versions.json) reproduziu **105/105 CRCs de importação e 28/28 de exportação**. O [registro dos provedores](../validation/synx-source-provider-evidence.json) distribui os 105 CRCs entre 89 do kernel e 16 dos módulos reconstruídos em fonte. O Kbuild gerou os CRCs do kernel e o modpost extraiu tipo de exportação e namespace dos objetos. Os CRCs dos módulos foram conferidos contra seus próprios arquivos .ko e contra o original SYNX. Os provedores são [hardware fence](msm-hw-fence-reconstruction.md), [IPCLITE](ipclite-reconstruction.md) e [remoteproc](rproc-qcom-common-ssr-order.md). As compilações históricas desses provedores podem usar metadados de diagnóstico para dependências.

O [KCFI](../validation/synx-source-kcfi.json) coincidiu em 26/26 funções exportadas. [Nome, licença, dependências, alias e vermagic](../validation/synx-source-linked-metadata.json) coincidiram. A comparação bruta encontrou 157/216 símbolos de função coincidentes por nome, tamanho e bytes. A [normalização de desvios diretos](../validation/synx-source-branch-review.json) encontrou 153/212 nomes únicos. As contagens usam critérios diferentes. A [comparação de runtime](../validation/synx-source-linked-runtime.json) ainda diverge em código e dados. O BTF foi omitido por falta de vmlinux. O Kbuild avisou que o Module.symvers global estava ausente e recebeu as tabelas de provedores explicitamente. Todos os CRCs importados foram conferidos após a ligação.

Esta é uma candidata parcial. Não há comprovação de equivalência funcional, aceitação pelo kernel ou funcionamento físico. Nenhum módulo foi instalado ou assinado nesta rodada.

## English

The [existing candidate](../drivers/synx-driver/) was rebuilt with hardware fence, remoteproc and extensible global data enabled. The [source manifest](../references/nx809j-synx-driver/sources.json) records revisions, hashes and changes. Enabling extensible global data raised raw function matches from 144 to 157.

The [linked module](../validation/synx-source-linked-versions.json) matched **105/105 import CRCs and 28/28 export CRCs**. The [provider record](../validation/synx-source-provider-evidence.json) identifies 89 kernel imports and 16 imports from source-built modules. Kbuild generated kernel CRCs and modpost extracted export kinds and namespaces from objects. Module CRCs were checked against each provider's own .ko and stock SYNX. The providers are [hardware fence](msm-hw-fence-reconstruction.md), [IPCLITE](ipclite-reconstruction.md) and [remoteproc](rproc-qcom-common-ssr-order.md). Historical provider builds may use diagnostic dependency metadata.

[KCFI](../validation/synx-source-kcfi.json) matched 26/26 exported functions. [Module metadata](../validation/synx-source-linked-metadata.json) matched. Raw comparison found 157/216 matching function symbols. Direct-branch normalization found 153/212 unique names. The measures differ. [Runtime comparison](../validation/synx-source-linked-runtime.json) still differs in code and data. BTF was skipped because vmlinux was unavailable. Kbuild warned about the missing global Module.symvers. Explicit provider tables were supplied and all imported CRCs were checked after linking.

Functional equivalence, kernel acceptance and hardware behavior remain unverified. No module was installed or signed in this round.

## Reproduzir / Reproduce

Use the prepared ARM64 kernel tree and output, the pinned Nubia header checkout, and the three source-built provider modules with their adjacent Module.symvers files. O script verifica os CRCs antes da ligação. / The script checks CRCs before linking.

~~~sh
bash tools/link_synx_source_review.sh "$HEADERS" "$KERNEL_SOURCE" "$KERNEL_OUT" \
  /path/new-output /path/stock/synx_driver.ko \
  /path/hw/msm_hw_fence.ko /path/ipc/ipclite.ko /path/rproc/rproc_qcom_common.ko
~~~

O compilador ARM64, llvm-nm, modprobe, Git e Python devem estar no ambiente. As comparações de funções e KCFI também usam pyelftools. / The ARM64 toolchain, llvm-nm, modprobe, Git and Python are required. Function and KCFI comparisons also use pyelftools.
