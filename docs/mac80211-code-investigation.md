# Investigação do código mac80211 · 29 de dezembro de 2026

## Resultado

A comparação anterior encontrou 1.013 nomes coincidentes após normalizar desvios diretos. O novo auditor também compara os destinos de relocações AArch64 suportadas. Nesse critério, a candidata recomendada tem 996 nomes coincidentes entre 1.614 nomes distintos. O módulo contém 1.625 símbolos de função, incluindo nomes repetidos. Seis nomes repetidos exigem pareamento individual.

O experimento com 32 bytes de espaço reservado após o trabalho de colisão de cor elevou a comparação para 1.506 nomes. A mudança isolada explica 510 correspondências adicionais. O experimento que também moveu `conf` para a posição antiga de `ieee80211_chanctx` chegou a 1.547. Essa segunda mudança reverte uma correção de corrupção de memória. Ambos os experimentos são exclusivamente diagnósticos.

| Critério do novo auditor | Candidata | Espaço reservado | Espaço e layout antigo de canal |
|---|---:|---:|---:|
| Correspondência normalizada | 996 | 1.506 | 1.547 |
| Instruções diferentes | 550 | 40 | 0 |
| Instruções e referências diferentes | 14 | 5 | 5 |
| Referências diferentes | 3 | 12 | 12 |
| Tamanho diferente | 26 | 26 | 25 |
| Referência sem resolução | 19 | 19 | 19 |
| Nome repetido | 6 | 6 | 6 |

Os valores contam nomes, não ocorrências de símbolos. Os critérios de comparação diferem do relatório anterior. A correspondência normalizada verifica instruções e identidades de referências suportadas. O conteúdo de cada objeto referenciado e o comportamento completo continuam sem prova.

## Diferenças identificadas

### Estrutura de link

A correção upstream de [bloqueio da detecção de colisão](https://github.com/torvalds/linux/commit/4cc6f3e5e5765abad9c091989970d67d8c1d2204) substitui `delayed_work` por `wiphy_delayed_work`. Nesta compilação os tamanhos são 104 e 72 bytes. A estrutura de link da candidata mede 920 bytes. A versão diagnóstica com o tipo antigo mede 952 bytes.

Em `ieee80211_tx`, a instrução que carrega a posição de `vif.hw_queue` usa `0x16da` no original e `0x16ba` na candidata. Os 32 bytes correspondem à diferença de tamanho. O experimento de espaço reservado confirmou a hipótese para 510 nomes. As estruturas são internas ao mac80211. A necessidade de preservar esse layout para algum consumidor externo ainda precisa ser verificada.

### Contexto de canal

Em `ieee80211_iter_chan_contexts_atomic`, o original passa `ctx + 0x98` como endereço de `conf`. A candidata usa `ctx + 0xa0`. O resultado é compatível com a ordem antiga e a ordem corrigida dos campos. O [commit upstream cf44e745048d](https://github.com/aosp-mirror/kernel_common/commit/cf44e745048df2c935cb37de16e0ca476003a3b1) move `conf` para o fim para evitar sobrescrita de `radar_detected` por estruturas com array flexível. Reverter a ordem no experimento acrescentou 41 correspondências. A candidata recomendada mantém a correção.

### Ordem de inicialização NSS

Em `sta_link_apply_parameters`, o original chama `__ieee80211_vht_handle_opmode` antes de `ieee80211_sta_init_nss`. A candidata inicializa NSS primeiro. O [commit upstream 819e0f1e58e0](https://git.zx2c4.com/linux-rng/commit/net/mac80211?id=819e0f1e58e0ba3800cd9eb96b2a39e44e49df97) explica que o tratamento VHT precisa da capacidade já inicializada. É uma diferença de comportamento relevante e a correção foi mantida.

### Parser, bloqueio e referências

O parser original tem 1.972 bytes e a candidata corrigida tem 2.308. A [revisão histórica](https://github.com/aosp-mirror/kernel_common/commit/9dedafd86e4dec2b8c299b4f68db1bb994c0ea0d), usada no experimento que reverteu correções, coincidiu no parser após normalização das relocações suportadas. As correções de herança de elementos e de bloqueio permanecem na candidata recomendada. A revisão histórica não deve ser instalada.

As 12 diferenças de referência do último experimento incluem caminhos de arquivos usados em avisos e nomes numerados de objetos gerados pelo compilador. Em quatro funções de interface, os valores imediatos observados também diferem em uma linha, junto a `ASSERT_RTNL`. A identidade e o conteúdo dos objetos de instrumentação ainda precisam de conferência. A auditoria conservadora mantém essas referências em revisão.

## Próximas verificações

A candidata recomendada preserva as correções de bloqueio e de contexto de canal. Priorizar os 25 nomes com tamanho diferente no último experimento, incluindo `ieee80211_register_hw`, `ieee80211_reconfig` e os parsers. Investigar os 19 nomes com referências sem resolução e os seis nomes repetidos. A divergência de tamanho pode decorrer de layout, compilação ou lógica. Cada caso exige análise própria.

Em seguida, conferir os objetos e tabelas de operações referenciados e executar testes de comportamento. A instalação continua pendente de autorização específica e de um plano de restauração. Nenhum módulo foi instalado nesta investigação.

## Evidências e reprodução

- [Resumo por nome e variantes](../validation/mac80211-layout-investigation.json)
- [Evidências selecionadas de chamadas e instruções](../validation/mac80211-selected-code-evidence.json)
- [Auditor de instruções e relocações](../tools/audit_arm64_function_differences.py)
- [Leitura de chamadas e palavras de instrução](../tools/inspect_arm64_function_calls.py)
- [Compilação diagnóstica](../tools/build_mac80211_layout_diagnostic.sh) e [resumo](../tools/summarize_mac80211_layout_audit.py)
- [Revisão da ABI](wireless-stack-review.md)

O auditor requer Python com pyelftools. A opção `--focus NOME` inclui diferenças de instruções para uma função. Referências anônimas e relocações sem suporte ficam pendentes. A comparação do original consigo mesmo produziu 1.588 nomes coincidentes, 20 com referência sem resolução e 6 com nomes repetidos. Os arquivos gerados pelos experimentos jamais devem ser instalados.

~~~sh
bash tools/build_mac80211_layout_diagnostic.sh \\
  "$KERNEL_SOURCE" "$PREPARED_KERNEL_OUT" "$CLANG_BIN" \\
  "$MAC_PROVIDER_SYMVERS" "$NEW_OUTPUT_DIR" --include-unsafe-chanctx-layout

python3 tools/audit_arm64_function_differences.py \\
  --stock "$STOCK_MAC_KO" --candidate "$NEW_OUTPUT_DIR/baseline.ko" \\
  --source-objects "$NEW_OUTPUT_DIR/net/mac80211" > "$BASELINE_REPORT"
~~~

Repita a auditoria com `layout-only.ko` e `layout-and-chanctx-unsafe.ko`. Passe os três relatórios ao resumo com `--baseline`, `--padding` e `--unsafe-chanctx`. Sem a opção de layout antigo, o script de compilação produz somente o diagnóstico de espaço reservado. Os caminhos de compilação e a versão do compilador podem alterar referências de diagnóstico.
