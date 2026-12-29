# cfg80211 e mac80211 · revisão offline / offline review

## Português

A opção `CONFIG_DEBUG_INFO_BTF_MODULES` alterava a definição de `struct module` usada no cálculo dos CRCs. A compilação anterior a desativava. Com a opção habilitada, a candidata `cfg80211` passou de 38/161 para 161/161 CRCs de exportação coincidentes. Um teste isolado manteve a proteção por assinatura desativada e confirmou os mesmos 161/161. A comparação usa CRCs gerados pela compilação, sem substituir valores nas exportações.

| Verificação | cfg80211 | mac80211 |
|---|---:|---:|
| CRCs de importação iguais aos originais | 195/195 | 316/318 |
| CRCs de exportação iguais aos originais | 161/161 | 141/142 |
| Funções com bytes e referências diretas coincidentes | 1.623 | 979 |

Em `mac80211`, faltam as importações `cancel_delayed_work_sync` e `delayed_work_timer_fn`. A candidata acrescenta `__kmalloc_large_noprof`, `param_ops_bool` e `wiphy_delayed_work_pending`. O CRC divergente é `ieee802_11_parse_elems_full`. A candidata foi vinculada às exportações geradas pela própria `cfg80211`. As referências aos dois primeiros símbolos ausentes aparecem no original em rotinas de gerenciamento de links. A origem da diferença de código ainda precisa ser localizada.

Nome, licença, dependências e aliases coincidem nos dois módulos. O vermagic ainda difere. As comparações de código cobrem referências diretas suportadas e não comprovam todos os dados, caminhos de execução ou funcionamento no aparelho. A geração final de BTF foi omitida pelo Kbuild por falta de `vmlinux` correspondente. Nenhuma candidata foi assinada, instalada ou carregada.

### Evidências e fontes

- [CRCs cfg80211](../validation/cfg80211-wifi-layout-versions.json) · [metadados](../validation/cfg80211-wifi-layout-metadata.json) · [relocações](../validation/cfg80211-wifi-layout-relocations.json)
- [CRCs mac80211](../validation/mac80211-wifi-layout-versions.json) · [metadados](../validation/mac80211-wifi-layout-metadata.json) · [relocações](../validation/mac80211-wifi-layout-relocations.json)
- [Experimentos de CRC](../validation/wifi-crc-experiments.json) · [comparação pública](../validation/wifi-public-reference-comparison.json)
- [457 verificações de tamanho e posição no BTF do aparelho](../validation/wifi-btf-layout-review.json) · [293 verificações em estruturas dos módulos públicos QPR1](../validation/wifi-btf-public-layout-review.json)
- [Fontes, revisões, licenças e hashes](../references/nx809j-wireless-stack/abi-investigation-sources.json) · [manifesto das fontes locais](../references/nx809j-wireless-stack/sources.json)

A referência pública Android 16 QPR1 tem 161/161 CRCs de exportação coincidentes em `cfg80211` e 141/142 em `mac80211`. Ela usa outro build e foi consultada somente para comparação. Os arquivos de referência não foram instalados. A imagem pública do kernel foi usada para extrair o BTF e a configuração correspondentes. O BTF permite conferir posições e tamanhos selecionados. Campos de bits e tipos transitivos continuam fora dessa prova.

A [documentação Linux sobre gendwarfksyms](https://docs.kernel.org/kbuild/gendwarfksyms.html) explica o cálculo de versões pelo DWARF. A [documentação de módulos](https://docs.kernel.org/kbuild/modules.html) explica a necessidade de `Module.symvers`. O [monitoramento de ABI do Android](https://source.android.com/docs/core/architecture/kernel/abi-monitor) descreve o escopo da KMI.

### Reprodução

O script exige fonte preparada em caminho sem espaços ou parênteses, saída de kernel previamente preparada, Clang Android r536225, `pahole` e ferramentas de módulos. A tabela de provedores do kernel é diagnóstica. A lista de proteção de módulos não está disponível e foi deixada vazia nesta comparação.

~~~sh
JOBS=8 bash tools/build_wireless_stack_review.sh \
  "$KERNEL_SOURCE" "$KERNEL_OUT" "$ANDROID_CLANG_BIN" \
  "$STOCK_MODULE_DIR" "$NEW_OUTPUT_DIR"
~~~

O BTF do aparelho foi lido por ADB com root. Para repetir a comparação de layout, use `tools/probe_wifi_btf_layout.py` com `--device-btf`, `--kernel-source`, `--kernel-out`, `--clang-bin` e `--output`. Para módulos com BTF dividido, informe também `--btf-base` e selecione estruturas com `--struct-only --struct NOME`. O extrator `tools/extract_gki_btf_config.py` aceita a imagem ARM64 descomprimida e grava em um diretório novo.

### Diagnóstico da diferença em mac80211

A reversão experimental do [commit upstream de detecção de colisão de cor](https://github.com/torvalds/linux/commit/4cc6f3e5e5765abad9c091989970d67d8c1d2204) em uma cópia isolada elevou as importações coincidentes para 318/318. As funções com referências diretas coincidentes passaram de 979 para 1.448. Permanecem duas importações adicionais e o CRC divergente de `ieee802_11_parse_elems_full`. O [relatório](../validation/mac80211-color-diagnostic.json) registra a comparação.

O commit upstream corrige um problema de bloqueio. Sua reversão pode reintroduzir esse problema. O resultado serve para localizar a diferença e permanece fora da candidata recomendada. O [script de diagnóstico](../tools/build_mac80211_color_diagnostic.sh) reproduz a reversão em uma cópia local. Ele exige a saída preparada do script da pilha e a tabela `mac-candidate-providers.symvers` dessa saída.

Na preparação de símbolos, excluir o provedor que se pretende usar remove seus símbolos da tabela. A ferramenta agora rejeita essa combinação de opções. Para vincular o Qualcomm à candidata `cfg80211`, exclua o módulo Qualcomm alvo e informe a candidata `cfg80211` como provedora.

### Próximo passo

Investigar a origem da diferença de `ieee802_11_parse_elems_full` e confirmar o comportamento de bloqueio no gerenciamento de colisão de cor. Recompilar os consumidores com os provedores corrigidos e comparar código e dados antes de planejar qualquer ensaio no telefone. Uma instalação exige autorização específica e plano de restauração.

## English

Enabling `CONFIG_DEBUG_INFO_BTF_MODULES` restored the `struct module` layout used for version calculation. The locally generated cfg80211 exports now match 161/161 stock CRCs. An isolated test confirmed the result with module signature protection disabled. The mac80211 candidate matches 316/318 imports and 141/142 exports. Its remaining export mismatch is `ieee802_11_parse_elems_full`.

The public Android 16 QPR1 reference has the same export match counts. The device BTF layout checks cover 457 selected sizes and offsets. Another 293 checks cover structures in the public QPR1 modules. Full runtime equivalence remains unverified. Vermagic differs, and BTF generation was skipped because the matching vmlinux was unavailable. No candidate was installed, signed or loaded. See the linked evidence and reproduction instructions above.

An isolated diagnostic reversal of the upstream color-collision locking fix matched 318/318 imports and 1,448 direct-reference function comparisons. It still has two extra imports and one different export CRC. The reversal may reintroduce the locking issue and is unsuitable for deployment.
