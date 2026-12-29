# QCACLD3 · revisão do caminho Wi-Fi

## Estado

A candidata (`qca_cld3_peach_v2`) permanece experimental e sem instalação. A análise compara código compilado, CRCs e alguns caminhos ARM64 com o módulo original do NX809J. A sondagem ADB é somente leitura. Os testes físicos do rádio e a aceitação pelo carregador continuam pendentes. Um par de imagens de teste e uma cópia de restauração foram preparados localmente.

A [fonte MiCode 137C](../references/micode-sm8850-qcacld3-137c/SOURCE.md) foi localizada em uma revisão fixada e comparada à base OnePlus. Ela compartilha a versão declarada do original, mas não foi identificada como a árvore exata da ZTE.

## Alterações e origem

- A [revisão de layout DP](../references/nx809j-qcacld3/micode-dp-layout-experimental.patch) traz quatro arquivos da referência MiCode para a base de trabalho. A variante inicial também alterava NUD e deslocava índices de configuração. Os testes de FISA e STC detectaram a diferença. A variante final preserva a ordem dos índices da base.
- O perfil experimental usa 32 filtros WoW e desativa a retenção ampliada de memória DBR. Os [ensaios de perfil](../validation/qcacld3-profile-probe-wowl.json) e [contexto DBR](../validation/qcacld3-profile-probe-dbr-context.json) registram as comparações isoladas.
- O [ajuste de enumeração](../references/nx809j-qcacld3/config-enum-132.patch) remove duas entradas não usadas pelo parser limitado a 132. O [ensaio isolado](../validation/qcacld3-config-enum132-sap-probe.json) reproduz o tamanho e as instruções mascaradas do manipulador SAP original.
- A [repetição de pré-alocação](../references/nx809j-qcacld3/prealloc-retry.patch) foi inferida do original. A função tenta até quatro vezes e retorna falha após quatro erros. O [teste ARM64](../validation/qcacld3-prealloc-retry-arm64.json) compara chamadas, avisos e retorno com serviços simulados.
- A [correção da condição LAPB](../references/nx809j-qcacld3/lapb-feature-guard.patch) reconhece a macro emitida pelo Kbuild. A [comparação isolada](../validation/qcacld3-lapb-guard-probe.json) reproduz os 236 bytes de instruções mascaradas da função original.
- O [tratamento experimental de P0 e P1](../references/nx809j-qcacld3/country-opm-experimental.patch) foi inferido da desmontagem ZTE. Ele encaminha os comandos privados ao controle de economia de energia existente. O [teste isolado](../validation/qcacld3-country-opm-probe.json) compara os resultados com serviços simulados.

## Validação e limites

A revisão compara funções e referências ELF diretas, com campos de relocação mascarados quando suportados. Nomes duplicados, destinos sem resolução e diferenças de layout exigem análise adicional. A contagem de correspondências não mede a cobertura funcional do rádio.

Os testes ARM64 simulam serviços externos. FISA e STC usam layouts inferidos, enquanto os testes de largura de canal, endereço MAC, pré-alocação e comandos de país exercitam entradas selecionadas. O teste de canal coincidiu em 17 cenários e o de comandos privados em 11. Os 17 cenários de fallback de MAC coincidiram. No teste de MAC com falha de alocação, o original chamou a liberação com ponteiro nulo e a candidata não. O retorno coincidiu. As tabelas de configuração e os CRCs são verificados separadamente. A auditoria da pilha utiliza também uma tabela diagnóstica de provedores externos.

O [comparador completo](../validation/qcacld3-micode-dp-v7-full.json) encontrou 18.287 nomes coincidentes com referências diretas e 929 diferentes ou sem resolução. Há 17 diferenças de tamanho na comparação de instruções. Entre elas está `wlan_cm_is_eht_allowed_for_current_security`, que ainda requer revisão. A [triagem](../validation/qcacld3-micode-dp-v7-instruction-classes.json) distingue diferenças de tamanho, imediatos e nomes duplicados. Os 14 casos selecionados de instruções tiveram chamadas locais normalizadas coincidentes. Essa análise não resolve todas as diferenças de referências.

O Kbuild avisou que `Module.symvers` do kernel não estava disponível e omitiu BTF pela ausência de `vmlinux`. A [auditoria independente](../validation/wifi-stack-micode-dp-v7-closure.json) confere os 595 CRCs de importação de QCACLD3 e os provedores selecionados da pilha. A compilação limpa de 837 objetos reproduziu o arquivo incremental no mesmo caminho de trabalho. A [evidência de compilação](../validation/qcacld3-micode-dp-v7-build.json) registra os hashes e os patches.

## Assinatura e imagens locais

O módulo recebeu uma assinatura de teste com o certificado público [Coding-BR QCACLD3 trial](../certificates/coding-br-qcacld3-trial.pem). A verificação CMS passou e o conteúdo assinado coincide com o ELF reduzido. A confiança do kernel nessa chave permanece sem teste. A chave privada fica somente na máquina local.

O [pré-teste das imagens](../validation/qcacld3-v7-image-preflight.json) verificou conteúdo, metadados, assinatura e AVB. Somente o arquivo do módulo foi trocado. O par anterior em `.build/qcacld3-v7-prepared/recovery/` coincide com os hashes lidos do aparelho. O par candidato está em `.build/qcacld3-v7-prepared/test/`. A [leitura atual](../validation/qcacld3-v7-device-baseline.json) encontrou o módulo original ativo, slot A, boot concluído e portadora Wi-Fi ativa. A disponibilidade atual do TWRP ainda precisa ser reconferida antes de gravar.

## Próxima validação física

1. Conferir o estado atual do aparelho, o slot ativo e a disponibilidade de recuperação pelo TWRP. Preservar cópias verificadas das partições e da configuração de boot.
2. Registrar uma linha de base do Wi-Fi original, incluindo associação, tráfego, bandas disponíveis, ponto de acesso e suspensão.
3. Solicitar autorização específica antes de qualquer carregamento, remoção, substituição ou gravação no aparelho. Preparar a restauração antes do teste.
4. Após autorização, reconferir o par ativo e a recuperação no TWRP. Se os pré-requisitos coincidirem, testar o par candidato e conferir identidade carregada e logs, associação e tráfego, reconexão, ponto de acesso, suspensão e recuperação. Restaurar a linha de base se houver falhas.

Mesmo com esses testes, a conclusão deve se limitar aos cenários observados. A equivalência integral com o original exige evidência adicional.

## Reprodução

Use a árvore preparada e o ambiente descritos na [revisão de configuração](qcacld3-config132-review.md). O diretório de saída precisa ser novo. Os ajustes novos são optativos.

~~~sh
NX_QCACLD_SEPARATE_LIM=1 NX_QCACLD_SEPARATE_SME=1 NX_QCACLD_MAX_CLIENTS=32 \
NX_QCACLD_CHANNEL_WIDTH_LIMIT=1 NX_QCACLD_CONFIG132=1 NX_QCACLD_STOCK_DEFAULTS=1 \
NX_QCACLD_MICODE_DP_LAYOUT=1 NX_QCACLD_STOCK_PROFILE_LAYOUT=1 \
NX_QCACLD_CONFIG_ENUM132=1 NX_QCACLD_PREALLOC_RETRY=1 \
NX_QCACLD_LAPB_GUARD=1 NX_QCACLD_COUNTRY_OPM=1 NX_QCACLD_STOCK_MODULE="$STOCK" \
  bash tools/build_qcacld_vendor_limit_full.sh "$PREPARED_SOURCE" "$KERNEL_SOURCE" \
  "$KERNEL_OUT" "$CLANG_BIN" "$LIVE_SYMVERS" "$NEW_OUTPUT" 12
~~~

## English summary

The experimental QCACLD3 candidate includes the pinned MiCode datapath layout and targeted fixes inferred from the NX809J stock module. Offline ELF, CRC, selected ARM64 emulation, signing and local image checks passed within the stated scope. Code differences remain. The module is uninstalled and hardware compatibility is unproven. A controlled device test requires specific authorization and a verified recovery path.
