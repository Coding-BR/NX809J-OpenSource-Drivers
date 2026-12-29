# QCACLD3 · compilação separada e limite de clientes

## Estado

A candidata continua **parcial** e não foi instalada. O perfil de 32 clientes
foi inferido de diferenças de layout do módulo original. Ele aproxima os
deslocamentos observados e melhora a comparação do binário. A quantidade de
clientes suportada pelo aparelho ainda precisa de validação funcional.

## Evidência do perfil

Na fonte selecionada, `HAL_NUM_STA` vale 41 sem a opção de clientes e vale
`WLAN_MAX_CLIENTS_ALLOWED + 3` quando a opção está definida. A candidata
anterior usava duas tabelas de 41 estruturas de 512 bytes em `hdd_adapter`.
Na função `hdd_open_adapter`, os argumentos de `hdd_sta_info_init` estavam
6.144 bytes adiante dos originais. A hipótese de 35 entradas explica essa
diferença com `2 × 6 × 512 = 6144` bytes.

Com `CONFIG_MAX_CLIENTS_ALLOWED=32`, os dois offsets passaram a coincidir.
A inicialização APF também passou a usar o mesmo offset de evento, 52.224
bytes, e as mesmas três escritas relativas na emulação. Os tipos privados do
original não estão disponíveis. A hipótese recebe apoio desses pontos e do
DWARF da candidata, que ainda não estabelece todo o layout do original.

[Antes](../validation/qcacld3-separate-lim-sme-station-layout.json) ·
[Depois](../validation/qcacld3-clients32-station-layout.json) ·
[APF](../validation/qcacld3-clients32-apf-layout-arm64.json) ·
[Auditoria das listas](../tools/audit_qcacld3_station_layout.py) ·
[Emulação APF](../tools/test_qcacld3_apf_layout_arm64.py)

## Compilação e comparação

As fontes LIM e SME foram compiladas separadamente para evitar a incorporação
em uma única unidade C, sem exigir suporte a objetos compostos aninhados no
Kbuild do kernel. Os ajustes ficam em
[LIM](../references/nx809j-qcacld3/separate-lim.patch) e
[SME](../references/nx809j-qcacld3/separate-sme.patch). O perfil também inclui
o [limite de atributos de configuração](qcacld3-vendor-limit.md).

| Perfil | Nomes coincidentes com referências diretas | Diferentes ou sem resolução |
| --- | ---: | ---: |
| Unidades agregadas | 17.096 | 2.124 |
| LIM separado | 17.444 | 1.775 |
| LIM e SME separados | 17.596 | 1.622 |
| LIM e SME separados, 32 clientes | 18.218 | 1.000 |

O SHA-256 da última candidata é
`d279f703a79cdc9e8a0e8527946a21b1b66c7e9cacf74e6b7e21b109571c2322`.
As dez tabelas selecionadas coincidiram. A auditoria da pilha não encontrou
falhas de CRC nos imports dos quatro módulos selecionados. Parte dos
provedores externos vem da tabela de diagnóstico. Isso ainda não comprova
carregamento, funcionamento do rádio ou compatibilidade integral.

[Comparação completa](../validation/qcacld3-clients32-full.json) ·
[Auditoria da pilha](../validation/wifi-stack-clients32-closure.json)

A classificação por instruções encontrou 18.719 nomes com bytes iguais após
mascarar relocações, 345 com diferenças apenas em imediatos MOV, 70 com outras
diferenças, 31 com tamanho diferente, 50 duplicados e três exclusivos da
candidata. O procedimento de relocações da comparação completa é mais
restritivo. A igualdade de bytes mascarados não compara os destinos.

Entre os 70 casos, 30 tiveram diferenças explicadas por deslocamentos de
chamadas BL que resolvem aos mesmos nomes locais. Outros 80 nomes tiveram
diferenças limitadas a MOVZ W2 imediatamente antes de
`__qdf_mem_malloc`, cujo terceiro argumento é a linha de origem. Essa
informação pode aparecer em diagnósticos de falha. A auditoria não compara
todas as referências diretas desses casos. Com a normalização adicional
dos argumentos de linha de alocação, 35 dos 70 casos coincidiram nessa
comparação limitada. Veja as [chamadas e linhas](../validation/qcacld3-clients32-local-calls-and-lines.json).

[Instruções](../validation/qcacld3-clients32-instructions.json) ·
[Lista para revisão](../validation/qcacld3-clients32-review-list.json) ·
[Chamadas locais](../validation/qcacld3-clients32-local-calls.json) ·
[Linhas de alocação](../validation/qcacld3-clients32-allocation-lines.json)

## Consulta a outra revisão pública

A versão registrada no original é `5.2.1.137C`. A
[revisão pública 152V](https://github.com/LineageOS/android_kernel_qcom_sm8850-modules/tree/f2ecb6a09ea56bd8ec9a0bfd2e97f45e200ab322/qcom/opensource/wlan/qcacld-3.0)
foi consultada para investigar diferenças do datapath. Seis das sete funções
selecionadas mantêm o mesmo texto da fonte 137C.
`hdd_set_channel_width` ganhou uma inicialização de fallback na revisão
posterior. O cabeçalho do datapath também mudou. Essas mudanças ainda não
foram aplicadas à candidata.

O cabeçalho `wlan_dp_priv.h` consultado no ramo público Oppo coincidiu em
SHA-256 com o da fonte OnePlus usada como base. A comparação detalhada da
revisão fixa 152V registra URLs e hashes em
[fontes comparadas](../validation/qcacld3-public-152v-source-comparison.json).
A procedência está em [fontes consultadas](../references/lineage-sm8850-qcacld3-152v/SOURCE.md).
O [comparador](../tools/compare_qcacld3_public_revision.py) pode ser executado
com `--source "$PREPARED_QCACLD"`.

## Testes locais

A emulação de `hdd_update_mac_config` cobriu nove casos ZTE e 16 casos do
arquivo alternativo. A candidata limita a leitura dos octetos ZTE e evita
liberar um ponteiro nulo após falha de alocação. Essas diferenças são
deliberadas. A leitura dos arquivos do aparelho coincidiu nos dois caminhos
emulados. Os endereços MAC foram omitidos dos relatórios.

[ZTE](../validation/qcacld3-clients32-zte-mac-arm64.json) ·
[Alternativo](../validation/qcacld3-clients32-mac-fallback-arm64.json) ·
[Arquivos do aparelho](../validation/qcacld3-clients32-device-mac-arm64.json)

Na [sondagem somente de leitura](../validation/wifi-live-clients32-readonly.json),
o Wi-Fi estava ativo com portadora. O identificador de `qca_cld3_peach_v2`
coincidiu com o original e diferiu da candidata. O de `cnss2` coincidiu
com a candidata CNSS2. Identificadores de compilação não comprovam o
funcionamento de todos os caminhos.

## Reproduzir

Use a árvore preparada e os pré-requisitos da [revisão QCACLD3](qcacld3-review.md).
O diretório de saída deve ser novo.

~~~sh
NX_QCACLD_SEPARATE_LIM=1 NX_QCACLD_SEPARATE_SME=1 NX_QCACLD_MAX_CLIENTS=32 \
  bash tools/build_qcacld_vendor_limit_full.sh "$PREPARED_SOURCE" "$KERNEL_SOURCE" \
  "$KERNEL_OUT" "$CLANG_BIN" "$SYMVERS" "$NEW_OUTPUT" 12
~~~

A compilação não instala o módulo. O próximo trabalho é revisar as diferenças
de datapath e as estruturas compartilhadas, depois planejar um teste no
aparelho com recuperação preparada e autorização específica. Não há
comprovação de compatibilidade de 100%.

A revisão posterior do limite de atributos está em [configuração 132](qcacld3-config132-review.md).
