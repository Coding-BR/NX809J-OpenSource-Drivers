# SYNX · ligação offline com provedores de fonte / Offline source-backed link

## Correção do callback / Callback fix

A candidata atual libera a memória do callback em todas as saídas de `synx_fence_enable_handler`. O original chama `kfree` depois da liberação da entrada, quando aplicável. O teste em host exercita sete caminhos com dependências simuladas. A [comparação ARM64](../validation/synx-free-callback-callback.json) encontrou 416 bytes em ambos os corpos, com instruções e relocações coincidentes ao ignorar três números de linha do diagnóstico. Essa comparação cobre apenas a função.

A [nova ligação](../validation/synx-free-callback-versions.json) mantém 105/105 CRCs de importação e 28/28 de exportação. [As funções](../validation/synx-free-callback-functions.json) têm 154/216 símbolos brutos coincidentes e a [comparação por nome único](../validation/synx-free-callback-branches.json) tem 150/212. Mudanças nos números de linha podem alterar bytes de diagnóstico. O [runtime ainda diverge](../validation/synx-free-callback-runtime.json). Duas compilações independentes tiveram [runtime normalizado coincidente entre si](../validation/synx-free-callback-repeat.json). Nenhum módulo foi instalado ou assinado.

The current candidate frees the work callback on every exit. The stock function calls `kfree` after releasing the map entry where applicable. Seven paths were exercised with host-side stubs. The ARM64 comparison matches instructions and relocations after accounting for three diagnostic line numbers. This covers one function only. The linked module retains all import and export CRCs, while whole-module runtime still differs. No device installation or signing occurred.

## Diagnóstico de diferenças / Difference audit

A auditoria também compara constantes de tamanho fixo em seções somente de leitura quando não contêm relocações. A [auditoria conservadora](../validation/synx-free-callback-printk-audit.json) separou 140 funções com instruções e referências normalizadas coincidentes e 55 com diferenças restritas a imediatos de diagnóstico antes de chamadas `_printk` no formato SYNX. Outras 13 de 208 funções compartilhadas com nome único exigem revisão por esse método. Quatro nomes duplicados ficam fora da contagem. [A tabela de cliente para núcleo](../validation/synx-free-callback-client-map.json) também coincidiu em instruções, limite, valor padrão e 14 entradas. A comparação reconhece apenas a sequência ARM64 específica observada. Dados de outras funções e comportamento permanecem em análise.

The audit also compares complete fixed-size read-only constants without relocations. The [conservative audit](../validation/synx-free-callback-printk-audit.json) found 140 normalized instruction/reference matches and 55 functions differing only in diagnostic immediates near SYNX-format `_printk` calls. Another 13 of 208 shared unique names require review. Four duplicate names are excluded. The [client-to-core lookup](../validation/synx-free-callback-client-map.json) also matched in instructions, bound, default and 14 table entries. The lookup checker accepts only the observed ARM64 instruction shape. Other referenced data and behavior remain under review.

## Registro anterior / Earlier record

## Português

A candidata anterior à correção do callback foi recompilada a partir da [cópia de fontes](../drivers/synx-driver/) com as opções de hardware fence, remoteproc e dados globais extensíveis. Os [arquivos e revisões de origem](../references/nx809j-synx-driver/sources.json) mantêm os hashes locais e as alterações. A opção de dados globais extensíveis elevou a comparação bruta de 144 para 157 funções coincidentes.

O [módulo ligado](../validation/synx-source-linked-versions.json) reproduziu **105/105 CRCs de importação e 28/28 de exportação**. O [registro dos provedores](../validation/synx-source-provider-evidence.json) distribui os 105 CRCs entre 89 do kernel e 16 dos módulos reconstruídos em fonte. O Kbuild gerou os CRCs do kernel e o modpost extraiu tipo de exportação e namespace dos objetos. Os CRCs dos módulos foram conferidos contra seus próprios arquivos .ko e contra o original SYNX. Os provedores são [hardware fence](msm-hw-fence-reconstruction.md), [IPCLITE](ipclite-reconstruction.md) e [remoteproc](rproc-qcom-common-ssr-order.md). As compilações históricas desses provedores podem usar metadados de diagnóstico para dependências.

O [KCFI](../validation/synx-source-kcfi.json) coincidiu em 26/26 funções exportadas. [Nome, licença, dependências, alias e vermagic](../validation/synx-source-linked-metadata.json) coincidiram. A comparação bruta encontrou 157/216 símbolos de função coincidentes por nome, tamanho e bytes. A [normalização de desvios diretos](../validation/synx-source-branch-review.json) encontrou 153/212 nomes únicos. As contagens usam critérios diferentes. A [comparação de runtime](../validation/synx-source-linked-runtime.json) ainda diverge em código e dados. O BTF foi omitido por falta de vmlinux. O Kbuild avisou que o Module.symvers global estava ausente e recebeu as tabelas de provedores explicitamente. Todos os CRCs importados foram conferidos após a ligação.

Esta é uma candidata parcial. Não há comprovação de equivalência funcional, aceitação pelo kernel ou funcionamento físico. Nenhum módulo foi instalado ou assinado nesta rodada.

## English

The earlier candidate was rebuilt from the [source copy](../drivers/synx-driver/) with hardware fence, remoteproc and extensible global data enabled. The [source manifest](../references/nx809j-synx-driver/sources.json) records revisions, hashes and changes. Enabling extensible global data raised raw function matches from 144 to 157.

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
