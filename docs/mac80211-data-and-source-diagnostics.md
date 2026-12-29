# mac80211 · tabelas e origem das diferenças

## Resultado

A candidata recomendada continua sendo a da [revisão da pilha](wireless-stack-review.md). Os experimentos desta página revertem correções em cópias locais exclusivamente para localizar diferenças. **Nenhum módulo diagnóstico deve ser instalado.** Nenhum módulo foi carregado ou gravado no aparelho nesta etapa.

O [comparador de objetos](../tools/audit_arm64_data_objects.py) encontrou 790 nomes coincidentes nos dados das seções selecionadas. Há dez nomes exclusivos de cada lado, todos com nomes de instrumentação ou identificadores numerados pelo compilador. A identidade dos pares numerados permanece em revisão. O controle com o original comparado consigo mesmo encontrou 800 nomes coincidentes.

As cinco tabelas de operações abaixo coincidem em tamanho, dados e destinos das relocações suportadas. Os nomes dos campos vêm do DWARF da candidata. A comparação dos destinos não prova a equivalência dos corpos das funções.

| Tabela | Ponteiros | Funções com correspondência normalizada |
|---|---:|---:|
| `mac80211_config_ops` | 97 | 42 |
| `ieee80211_ethtool_ops` | 9 | 4 |
| `ieee80211_dataif_ops` | 7 | 2 |
| `ieee80211_dataif_8023_ops` | 8 | 2 |
| `ieee80211_monitorif_ops` | 7 | 3 |

As demais entradas apontam para funções com diferenças de instrução, tamanho ou referências, nomes repetidos e símbolos externos. O [mapa por campo](../validation/mac80211-callbacks.json) registra cada entrada e a classificação da auditoria de código.

## Diferenças localizadas

- A reversão diagnóstica do trecho de `cfg.c` do [commit ae07daf440d3](https://github.com/aosp-mirror/kernel_common/commit/ae07daf440d3220d0986e676317a5da66e4f9dfd) fez `ieee80211_del_intf_link` coincidir após normalização. A correção mantém o ID válido durante a limpeza e passa uma máscara sem o link ao mac80211. O trecho correspondente de `cfg80211_remove_link` já coincide em bytes com o original. As duas partes devem permanecer coordenadas.
- A reversão diagnóstica do [commit 393b6bc174b0](https://github.com/aosp-mirror/kernel_common/commit/393b6bc174b0dd21bb2a36c13b36e62fc3474a23) e o ajuste de layout diagnóstico fizeram `ieee80211_get_tx_power` coincidir. A correção evita consultar o driver com uma interface parada e dados privados não inicializados.
- `ieee80211_set_tx_power` continua divergente. Os ajustes de [potência com emulação de canal](https://github.com/aosp-mirror/kernel_common/commit/8dd0498983eef524a8d104eb8abb32ec4c595bec) e de [interface monitor](https://github.com/aosp-mirror/kernel_common/commit/8f4fa0876231c426f880a2bff25ac49fac67d805) alteram esse caminho. A reversão parcial de `cfg.c` gerou 492 bytes contra 508 no original. A análise ainda não explica toda a diferença.
- `ieee80211_register_hw` permanece diferente após a reversão diagnóstica de [suporte DFS com múltiplos rádios](https://github.com/aosp-mirror/kernel_common/commit/a01b1e9f9955679fa04adead06c100022e313e55). O resultado tem 3.204 bytes contra 3.260 no original. A candidata recomendada conserva o suporte mais recente.
- A reversão de [reativação das filas após falha de retomada](https://github.com/aosp-mirror/kernel_common/commit/6ec6025cc666c5368e483067911939ccbd2b685b), junto ao layout diagnóstico, reduziu `ieee80211_reconfig` de 5.920 para 5.832 bytes. O original tem 5.824. A correção permanece na candidata.
- `ieee80211_start_ap` passou a apresentar apenas diferenças de referência no experimento com layout reservado. As primeiras referências examinadas são mensagens de aviso com caminhos de compilação distintos. `ieee80211_check_rate_mask` segue com 124 bytes no original e 180 na candidata.

As reversões em `cfg.c` são parciais quando o commit também altera outros arquivos. Elas servem para atribuir diferenças locais, sem estabelecer que o módulo antigo foi recuperado integralmente. Os experimentos de layout descritos na [investigação de código](mac80211-code-investigation.md) também modificam estruturas privadas.

## Testes locais de comportamento

As quatro funções de potência, exclusão de link e máscara de taxas foram extraídas sem alterações das fontes da candidata e executadas em um programa de teste no computador. Os serviços do kernel são simulados. Os testes cobrem valores de potência inválidos, interfaces comuns e monitor, atualização de potência global, interface parada, potência indefinida, máscara de link preservada e caminhos de taxas com e sem interseção. A compilação habilitou o detector de comportamento indefinido.

Os testes passaram. Eles não executam o código ARM64 do módulo nem validam concorrência, firmware ou rádio. [Resultado](../validation/mac80211-callback-tests.json) · [Testes](../tests/mac80211_callbacks_harness.c) · [Executor](../tools/test_mac80211_callbacks.py)

Um segundo teste executou as instruções ARM64 da candidata em Unicorn. Foram verificados a máscara de remoção de link, os caminhos de leitura de potência, a propagação de erro do driver e a instrumentação com a ramificação estática habilitada. A memória, as chamadas ao driver e o escalonador foram simulados. [Resultado ARM64](../validation/mac80211-arm64-callback-tests.json) · [Executor](../tools/test_mac80211_arm64_callbacks.py)

~~~sh
python3 tools/test_mac80211_callbacks.py --source-dir "$CANDIDATE_MAC_SOURCE"
~~~

## Evidências e reprodução

- [Objetos e relocações](../validation/mac80211-data-objects.json)
- [Campos e funções das tabelas](../validation/mac80211-callbacks.json)
- [Comparações de variantes](../validation/mac80211-source-diagnostics.json)
- [Patches de cfg.c](../references/nx809j-wireless-stack/diagnostic-cfg/SHA256SUMS) e [patches de main.c e util.c](../references/nx809j-wireless-stack/diagnostic-source/SHA256SUMS)
- [Compilação diagnóstica de cfg.c](../tools/build_mac80211_cfg_diagnostic.sh) e [de main.c e util.c](../tools/build_mac80211_source_diagnostic.sh)
- [Resumo dos experimentos](../tools/summarize_mac80211_source_diagnostics.py)

O comparador exige Python com pyelftools. O resumo de callbacks exige também `pahole` e o ELF da candidata com DWARF. Use os caminhos da [revisão da pilha](wireless-stack-review.md#reprodução) para compilar a candidata base. Cada script de diagnóstico exige uma pasta de saída nova e a tabela de provedores usada na compilação.

O próximo passo é aprofundar os caminhos de potência, registro, retomada e controle de taxa e conferir a integração com `cfg80211`, `cnss2` e `qca_cld3_peach_v2`. A validação funcional exige ensaios no aparelho com recuperação preparada e autorização específica para carregar ou substituir módulos.
