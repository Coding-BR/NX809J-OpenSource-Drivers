# QCACLD3 · configuração de Wi-Fi até o índice 132

## Estado

A candidata é experimental e permanece fora do aparelho. A validação local
cobre apenas os caminhos indicados abaixo. A compatibilidade integral do
rádio ainda não foi demonstrada.

## Limite dos atributos

O original usa o limite 132 nos parsers de configuração de canal, UL MU e
nos comandos de leitura e escrita. A fonte pública 137C inclui atributos
adicionais até 137. A política do original tem 133 entradas de 16 bytes,
totalizando 2.128 bytes. A candidata anterior tinha 138 entradas.

As alterações [de canal](../references/nx809j-qcacld3/channel-width-config-limit.patch)
e [da política](../references/nx809j-qcacld3/config-policy-132.patch)
restringem os parsers e a tabela ao intervalo observado. O manipulador dos
atributos adicionais de máscara de transmissão foi removido desse caminho.
As diretivas `#line` preservam a numeração de diagnóstico dos trechos
seguintes na fonte local.

[Política anterior](../validation/qcacld3-width132-config-policy.json) ·
[Política atual](../validation/qcacld3-config132-policy.json) ·
[Teste de canal anterior](../validation/qcacld3-clients32-channel-width-before.json) ·
[Teste de canal atual](../validation/qcacld3-config132-channel-width-arm64.json)

O teste executa a função ARM64 com serviços e validação de atributos
simulados. O comparador de política mostra os bytes das entradas sem resolver
relocações. A busca por MOVZ próximo da chamada é uma heurística, conferida
também na desmontagem dos quatro parsers.

## Metadados e dependências

A tabela diagnóstica anterior atribuía muitos símbolos a `vmlinux`, o que
alterava a lista `depends` produzida pelo Kbuild. A
[sondagem de propriedade](../validation/qcacld3-live-ownership.json) leu
somente os nomes e proprietários dos imports em `/proc/kallsyms` e
conferiu os CRCs com o módulo original e a tabela diagnóstica. O relatório
não guarda endereços. A origem observada não substitui a análise dos
exportadores.

A compilação usa a lista observada e a versão declarada pelo módulo original.
O kernel em execução tem outro texto de release. A correspondência dos
metadados não prova que o carregador aceitará o módulo.

[Metadados e CRCs](../validation/qcacld3-config132-metadata.json) ·
[Dependências da pilha](../validation/wifi-stack-config132-closure.json) ·
[Sondagem ADB](../validation/wifi-live-config132-readonly.json)

## Resultado da candidata

O SHA-256 do módulo é
`c9bf907d71b2b0f68d5e3281f1fc67844558dcfbfd8833b1f804ca4d9f19a383`.
A comparação de referências diretas encontrou 18.236 nomes coincidentes e
981 diferentes ou sem resolução. As dez tabelas selecionadas coincidiram.
A classificação de instruções encontrou 51 nomes com outras diferenças e
349 com diferenças apenas em imediatos MOV. A análise limitada de chamadas
locais e linhas de alocação explicou 20 dos 51 casos. As demais referências
e a semântica ainda exigem revisão.

Os 17 casos de canal coincidiram na emulação. Os nove casos ZTE de MAC
coincidiram na saída de endereços, com uma diferença deliberada na liberação
de ponteiro nulo. Os 17 casos alternativos coincidiram nos campos comparados.
Os 595 CRCs de importação e os metadados selecionados coincidiram com o
original. A auditoria dos quatro módulos não encontrou falhas de CRC.

[Comparação de código](../validation/qcacld3-config132-full.json) ·
[Instruções](../validation/qcacld3-config132-instructions.json) ·
[Revisão de chamadas](../validation/qcacld3-config132-local-calls-and-lines.json) ·
[MAC ZTE](../validation/qcacld3-config132-mac-arm64.json) ·
[MAC alternativo](../validation/qcacld3-config132-mac-fallback-arm64.json)

## Limites de execução

O teste [FISA](../validation/qcacld3-config132-fisa-layout-arm64.json)
mostra escritas em offsets e tamanhos diferentes no estado privado.
O original escreve 4 bytes no primeiro campo observado e a candidata escreve
1 byte. Isso exige investigação da disposição e dos consumidores do estado.
Nos quatro vetores simulados, os valores coincidiram após mapear os campos
pelos offsets inferidos. Esse mapeamento é uma hipótese limitada aos
inicializadores. A diferença isolada não comprova uma falha de ABI externa.

A auditoria de CRC usa os quatro módulos selecionados e uma tabela externa
de diagnóstico. O módulo não foi assinado nem carregado. A compilação
também não gerou BTF por falta do `vmlinux` correspondente. Não houve teste
de associação, tráfego, suspensão, recuperação ou rádio no aparelho.

## Reproduzir

Use a árvore preparada e as ferramentas da [revisão 32 clientes](qcacld3-clients32-review.md).
A coleta abaixo exige acesso ADB de leitura ao aparelho conectado. O diretório
de saída da compilação deve ser novo.

~~~sh
python3 tools/collect_qcacld3_live_ownership.py --adb "$ADB" \
  --stock "$STOCK" --symvers "$BASE_SYMVERS" \
  --output-symvers "$LIVE_SYMVERS" > "$OWNERSHIP_REPORT"

NX_QCACLD_SEPARATE_LIM=1 NX_QCACLD_SEPARATE_SME=1 NX_QCACLD_MAX_CLIENTS=32 \
NX_QCACLD_CHANNEL_WIDTH_LIMIT=1 NX_QCACLD_CONFIG132=1 NX_QCACLD_STOCK_MODULE="$STOCK" \
  bash tools/build_qcacld_vendor_limit_full.sh "$PREPARED_SOURCE" "$KERNEL_SOURCE" \
  "$KERNEL_OUT" "$CLANG_BIN" "$LIVE_SYMVERS" "$NEW_OUTPUT" 12
~~~

O perfil salvo na árvore de saída mantém o limite de clientes e o release
em recompilações incrementais. A instalação exige autorização específica.
