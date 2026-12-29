# cfg80211 e mac80211 · revisão offline / offline review

## Português

A árvore local do kernel NX809J 6.12.23 contém as fontes de `cfg80211` e `mac80211`. Ambas foram compiladas em cópias isoladas. A [sondagem somente leitura](../validation/wifi-stack-device-readonly-20261229.json) confirmou os build IDs originais ativos no aparelho. Nenhum candidato foi instalado ou carregado.

| Módulo | CRCs de importação coincidentes | CRCs de exportação coincidentes | Resultado |
|---|---:|---:|---|
| `cfg80211` | 195/195 do original | 38/161 | Uma importação adicional na candidata |
| `mac80211` | 237/318 do original | 63/142 | 79 CRCs importados divergentes, dois ausentes e três adicionais |

A compilação de `mac80211` usou as exportações geradas pela candidata `cfg80211`. Uma primeira tentativa com a tabela do original falhou porque `wiphy_delayed_work_pending` estava ausente da tabela diagnóstica. A candidata forneceu esse símbolo com CRC diferente do original. Nome, licença, aliases e dependências coincidem nos dois módulos. O `vermagic` difere e a comparação normalizada de código e dados falhou.

Foi usado um diretório separado de configuração, com os dois módulos habilitados e BTF desativado para preparar a compilação local. A tabela de símbolos veio dos módulos originais locais. A atribuição de `rfkill` e `libarc4` foi inferida. Os resultados exigem investigação dos tipos públicos e das opções de configuração antes de qualquer ensaio no aparelho.

### Fontes e reprodução

O [manifesto](../references/nx809j-wireless-stack/sources.json) registra os hashes e avisos de licença dos arquivos das duas árvores e dos cabeçalhos públicos principais. A origem é o arquivo local fornecido para o projeto. A revisão Git original não está disponível. O hash do manifesto identifica o conjunto registrado. Nenhuma fonte original foi alterada.

O script exige uma árvore preparada em um caminho sem espaços ou parênteses para o Kbuild e uma saída nova. A preparação da saída modifica apenas a cópia da configuração.

~~~sh
JOBS=8 bash tools/build_wireless_stack_review.sh \
  "$KERNEL_SOURCE" "$KERNEL_OUT" "$ANDROID_CLANG_BIN" \
  "$STOCK_MODULE_DIR" "$NEW_OUTPUT_DIR"
~~~

[CRCs cfg80211](../validation/cfg80211-wifi-review-versions.json) · [CRCs mac80211](../validation/mac80211-wifi-review-versions.json) · [Metadados cfg80211](../validation/cfg80211-wifi-review-metadata.json) · [Metadados mac80211](../validation/mac80211-wifi-review-metadata.json) · [Código cfg80211](../validation/cfg80211-wifi-review-runtime-summary.json) · [Código mac80211](../validation/mac80211-wifi-review-runtime-summary.json)

## English

Both modules were built from isolated copies of the local NX809J kernel source. The read-only device snapshot matched the live build IDs to the original modules. Neither candidate was installed or loaded.

The cfg80211 candidate matches 195 original import CRCs and 38 of 161 export CRCs. The mac80211 candidate matches 237 of 318 original import CRCs and 63 of 142 export CRCs. It was linked against the candidate cfg80211 exports. Both have differing vermagic and normalized runtime comparisons. The configuration was prepared separately with BTF disabled. The diagnostic symbol table uses inferred ownership for rfkill and libarc4. Public types and configuration differences need further review before device testing.
