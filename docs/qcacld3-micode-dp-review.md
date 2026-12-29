# QCACLD3 · revisão do caminho Wi-Fi

## Estado

A candidata v7 `qca_cld3_peach_v2` foi testada no NX809J. A [v9 está ativa](qcacld3-eht-security-v9.md). O boot, a identidade do módulo e a conectividade Wi-Fi em 5 GHz foram confirmados. A reconstrução permanece parcial e a compatibilidade integral ainda não foi demonstrada.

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

O [comparador completo](../validation/qcacld3-micode-dp-v7-full.json) encontrou 18.287 nomes coincidentes com referências diretas e 929 diferentes ou sem resolução. Há 17 diferenças de tamanho na comparação de instruções. Entre elas está `wlan_cm_is_eht_allowed_for_current_security`, cuja revisão está na [v9](qcacld3-eht-security-v9.md). A [triagem](../validation/qcacld3-micode-dp-v7-instruction-classes.json) distingue diferenças de tamanho, imediatos e nomes duplicados. Os 14 casos selecionados de instruções tiveram chamadas locais normalizadas coincidentes. Essa análise não resolve todas as diferenças de referências.

O Kbuild avisou que `Module.symvers` do kernel não estava disponível e omitiu BTF pela ausência de `vmlinux`. A [auditoria independente](../validation/wifi-stack-micode-dp-v7-closure.json) confere os 595 CRCs de importação de QCACLD3 e os provedores selecionados da pilha. A compilação limpa de 837 objetos reproduziu o arquivo incremental no mesmo caminho de trabalho. A [evidência de compilação](../validation/qcacld3-micode-dp-v7-build.json) registra os hashes e os patches.

## Assinatura e imagens locais

O módulo recebeu uma assinatura de teste com o certificado público [Coding-BR QCACLD3 trial](../certificates/coding-br-qcacld3-trial.pem). A verificação CMS passou e o conteúdo assinado coincide com o ELF reduzido. O ensaio confirmou que o kernel carregou o arquivo assinado. A política de exigência de assinatura e a origem da confiança na chave não foram isoladas. A chave privada fica somente na máquina local.

O [pré-teste das imagens](../validation/qcacld3-v7-image-preflight.json) verificou conteúdo, metadados, assinatura e AVB. Somente o arquivo do módulo foi trocado. O par anterior em `.build/qcacld3-v7-prepared/recovery/` coincide com os hashes lidos do aparelho. O par candidato está em `.build/qcacld3-v7-prepared/test/`. A [leitura anterior](../validation/qcacld3-v7-device-baseline.json) encontrou o módulo original ativo, slot A, boot concluído e portadora Wi-Fi ativa. O TWRP foi reconferido antes da gravação.

## Ensaio v7 no aparelho

O TWRP conferiu o slot A, os mapeamentos, os tamanhos, as montagens e os hashes das duas partições e dos backups. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O par de restauração permaneceu disponível e não precisou ser gravado.

O Android concluiu o boot com SELinux enforcing. O Build ID carregado coincide com o da candidata assinada Coding-BR. A conexão em 5745 MHz respondeu a 10/10 pacotes ao gateway. Após desligar e ligar o Wi-Fi, a reconexão respondeu a 5/5 pacotes. [Resultado no aparelho](../validation/qcacld3-v7-device-result.json) · [Pré-teste das imagens](../validation/qcacld3-v7-image-preflight.json)

O registro do kernel contém mensagens de interrupção de despertar HIF com nível de log fatal. A função correspondente coincidiu em instruções mascaradas com a original. Também apareceu uma mensagem de atributo de largura de canal ausente durante a alternância. [Comparação das funções](../validation/qcacld3-v7-wake-log-comparison.json) Os contadores do buffer de logs podem variar com a rotação. O ensaio não estabeleceu o impacto energético dessas mensagens.

Uma transferência TCP sintética local enviou 64 MiB em cada sentido pela interface Wi-Fi até um computador cabeado. As contagens coincidiram. O servidor mediu aproximadamente 202 Mbit/s no envio ao telefone e 314 Mbit/s no recebimento. O teste foi curto e o envio inclui o efeito dos buffers de rede. [Medições](../validation/qcacld3-v7-local-tcp.json) · [Procedimento reproduzível](../tools/measure_qcacld3_local_tcp.py)

Uma segunda execução transferiu 512 MiB em cada sentido em cerca de 32 segundos no total. O servidor mediu aproximadamente 243 Mbit/s no envio e 302 Mbit/s no recebimento. Os contadores de erros e descartes não aumentaram durante a transferência. [Resultado e contadores](../validation/qcacld3-v7-extended-tcp.json) O teste continua limitado a uma rede e a um período curto. Para repetir, use `python3 tools/measure_qcacld3_local_tcp.py --adb /caminho/para/adb --mib 512`.

Ainda faltam testes de vazão por períodos maiores, outras bandas e pontos de acesso, suspensão e retomada, hotspot, coexistência com Bluetooth, roaming e recuperação de firmware. As diferenças de código e esses cenários impedem afirmar compatibilidade de 100%.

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

The signed Coding-BR candidate is live on the NX809J. Boot, loaded identity and selected 5 GHz connectivity and reconnection checks passed. Full equivalence remains unproven. The remaining tests and HIF wake-log observations are documented above.
