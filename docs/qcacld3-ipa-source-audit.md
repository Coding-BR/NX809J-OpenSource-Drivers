# QCACLD3 e IPA · Auditoria offline / Offline audit

## Português

A ligação de diagnóstico do QCACLD3 usa 595 CRCs com origem identificada em fontes compiladas. O módulo do Wi‑Fi continua em reconstrução. Os provedores abaixo têm níveis diferentes de validação.

| Origem | CRCs usados pelo QCACLD3 |
|---|---:|
| Objetos do kernel | 429 |
| CNSS2 auditado | 66 |
| Seis módulos com comparação estrita | 26 |
| cfg80211 parcial | 43 |
| IPA compilado, escopo das funções usadas | 28 |
| Objetos de remoteproc e WALT | 3 |

O IPA gerou um `ipam.ko` offline. As 1.865 funções nomeadas únicas coincidem em bytes no comparador usado. Os 1.569 prefixos KCFI compartilhados coincidem. Os 293 CRCs de exportação foram gerados pela compilação e coincidem com o original. Os 382 CRCs de importação também coincidem, com valores do original usados na tabela diagnóstica de ligação. A ordem da lista `depends` difere, embora os conjuntos sejam iguais. A licença e a versão de compilação coincidem.

Na parte consumida pelo Wi‑Fi, 27 funções têm referências diretas coincidentes. Em `ipa_setup_sys_pipe`, a referência restante aponta para uma tabela anônima de 468 bytes. A tabela coincide, não contém relocações no intervalo analisado e seus 117 valores estão alinhados dentro da função. Os dados transitivos e o comportamento físico permanecem sem validação integral.

Uma diferença anterior em funções QMI foi corrigida com o cabeçalho público OnePlus SM8850. O campo de mutex presente no cabeçalho da árvore de kernel preparada acrescentava 48 bytes à estrutura de transação usada na compilação. O cabeçalho da fonte pública selecionada remove essa diferença de layout. A correspondência em bytes das funções nomeadas aumentou de 1.845 para 1.865. A compatibilidade do conjunto inteiro ainda exige análise das relocações, dos dados e da integração.

A comparação das referências também revelou que a configuração preparada selecionava `modem` para o subsistema local. O original referencia `mpss`. A compilação diagnóstica do IPA passou a habilitar `CONFIG_QCOM_Q6V5_PAS` e a auditoria verifica as referências a `mpss` em duas funções. Após a correção, 1.812 funções coincidem no comparador de referências diretas e 53 continuam divergentes ou sem resolução. Em 51 delas, as únicas diferenças classificadas são posições de dados anônimos em `.rodata`. Nas outras duas, as referências coincidem e incluem destinos sem resolução. Esses casos ainda precisam de análise dos dados referenciados.

Uma análise adicional verificou 37 de 39 janelas de 32 bytes nos destinos anônimos. Duas janelas exigiram examinar os limites dos dados. A comparação das tabelas de protocolo Ethernet e atributos MAC confirmou seis valores de 32 bits em cada tabela, sem relocações no intervalo. As três funções que as usam têm bytes e referências normalizadas coincidentes. As janelas maiores incluíam dados vizinhos. A equivalência das demais referências e de seus destinos continua pendente.

Os dois símbolos SSR de remoteproc e o símbolo WALT foram compilados em objetos de módulo e coincidem em bytes, KCFI e referências diretas. Esses objetos cobrem apenas os símbolos usados nesta ligação. As diferenças conhecidas dos módulos completos de remoteproc e WALT permanecem registradas em seus relatórios.

O candidato QCACLD3 foi compilado com a mesma tabela de ligação produzida pelo procedimento de fontes. O resultado manteve 595/595 CRCs de importação e 792/792 casos sintéticos da máscara de cadeia. A comparação de referências diretas encontrou 18.291 nomes coincidentes e 925 divergentes ou sem resolução. Esses números não demonstram equivalência integral do Wi‑Fi. Nenhum módulo foi assinado, instalado ou carregado nesta rodada.

### Fontes e evidências

- [Manifesto IPA com hashes e origem por arquivo](../references/oneplus-sm8850-dataipa-c368/manifest.json)
- [Fonte OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/c36883418ca9ecd2c1e6e4a917ee319e3adaa6be/vendor/qcom/opensource/dataipa)
- [Variante de ipa.c do repositório público do aparelho](https://github.com/hsyscq/hongmo11/blob/3ea05dd4de1901cb50ddfcf2a8a248eda915ee38/vendor/qcom/opensource/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa.c)
- [Cabeçalho RMNET](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/uapi/linux/msm_rmnet.h) e [cabeçalho QMI](../references/oneplus-sm8850-icnss2/include/linux/soc/qcom/qmi.h)
- [Auditoria do IPA completo](../validation/qcacld3-ipa-full-audit.json) e [objetos das 28 funções](../validation/qcacld3-ipa-object-audit.json)
- [Comparação de referências e seções do IPA](../validation/qcacld3-ipa-runtime-summary.json) e [nomes pendentes](../validation/qcacld3-ipa-direct-unresolved.json)
- [Classificação das referências pendentes](../validation/qcacld3-ipa-direct-classification.json)
- [Janelas de dados](../validation/qcacld3-ipa-anonymous-windows.json) e [provas das duas tabelas](../validation/qcacld3-ipa-table-proofs.json)
- [Auditoria remoteproc e WALT](../validation/qcacld3-last-provider-audit.json)
- [Provedores por símbolo](../validation/qcacld3-all-source-providers.json) e [resumo](../validation/qcacld3-all-source-summary.json)
- [Comparação básica](../validation/qcacld3-all-source-baseline.json), [relocações](../validation/qcacld3-all-source-relocations.json) e [testes sintéticos](../validation/qcacld3-all-source-chain-mask.json)

### Reprodução

Use o Clang Android r536225, uma árvore Kbuild ARM64 preparada, `modprobe`, Git, curl e Python com pyelftools. Os caminhos de saída devem ser novos. O procedimento não acessa o telefone.

~~~sh
export TEST_PYTHON=/caminho/python-com-pyelftools
bash tools/fetch_qcacld3_ipa_sources.sh "$IPA_CHECKOUT"
bash tools/build_qcacld3_ipa_objects.sh "$IPA_CHECKOUT" "$PROJECT_SOURCE" \
  "$KERNEL_SOURCE" "$KERNEL_OUT" "$CLANG_BIN" "$STOCK_DIR" "$IPA_BUILD"
bash tools/build_qcacld3_ipa_full.sh "$IPA_CHECKOUT" "$PROJECT_SOURCE" \
  "$KERNEL_SOURCE" "$KERNEL_OUT" "$CLANG_BIN" "$STOCK_DIR" "$IPA_FULL_BUILD"
export PATH="$CLANG_BIN:$PATH"
"$TEST_PYTHON" tools/build_qcacld3_last_providers.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --output "$LAST_PROVIDER_BUILD"
~~~

Para comparar as referências e seções do módulo completo, execute `tools/compare_qcacld3_relocations.py` e `tools/compare_module_runtime.py` com o módulo original e o candidato. O segundo aceita `--codetag-lines --named-bss`. A comparação normalizada das seções permaneceu inconclusiva. Os objetos de dados contêm símbolos sobrepostos ou duplicados, e as posições de dados anônimos ainda precisam ser relacionadas. Use `tools/summarize_qcacld3_ipa_runtime.py` para resumir as duas saídas JSON.

Os scripts `tools/classify_qcacld3_ipa_direct.py`, `tools/compare_qcacld3_ipa_anonymous.py` e `tools/prove_qcacld3_ipa_tables.py` registram a classificação e as comparações limitadas das tabelas.

Para repetir a ligação, siga também a [preparação do QCACLD3](qcacld3-source-link.md). Exporte `IPA_BUILD`, `IPA_FULL_BUILD` e `LAST_PROVIDER_BUILD` antes de executar `tools/build_qcacld3_source_link.sh`. A tabela de ligação desta rodada foi idêntica à usada na compilação do candidato QCACLD3. A compilação completa do IPA utiliza uma tabela diagnóstica de importações do módulo original.

## English

All 595 QCACLD3 import CRCs now have identified source-built providers in the diagnostic link table. The table includes 71 symbols from partially audited modules and three from scoped objects. The full IPA diagnostic module has 1,865 matching named function bodies, 1,569 matching shared KCFI tags and 293 matching exports. Its 382 import CRCs were supplied from the stock module for diagnostic linking. Dependency sets match, with a different order.

The 28 IPA functions used by Wi‑Fi match in raw bytes and KCFI. Direct references match for 27 functions. A bounded 468-byte table resolves the remaining reference in `ipa_setup_sys_pipe`. The public QMI header corrected a 48-byte transaction layout difference in the prepared kernel tree. Full runtime equivalence and hardware behavior remain unverified.

The IPA build now enables `CONFIG_QCOM_Q6V5_PAS` to match the stock `mpss` subsystem name. The audit checks its references in two functions. The direct-reference comparator matches 1,812 functions and leaves 53 differing or unresolved. For 51, the only classified differences are anonymous `.rodata` offsets. Two have identical references containing unresolved targets. The referenced data requires further review.

Thirty-seven of 39 bounded 32-byte windows matched. Two tables were then checked at their six-entry boundaries. The Ethernet protocol and MAC attribute tables match without relocations, as do the normalized references and raw bytes of their three functions. Other referenced data remains unverified.

The QCACLD3 candidate has 595 matching import CRCs and passes 792 synthetic chain-mask cases. Its direct-reference comparison still has 925 differing or unresolved names. No module was signed, installed or loaded. The Portuguese section contains source links and reproduction commands.
