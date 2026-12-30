# QCACLD3 · cadeias de rádio v10

## Estado no aparelho

A v10 assinada com o certificado de teste Coding-BR está carregada no NX809J. O boot concluiu com SELinux enforcing, e a identidade do módulo e os hashes das duas partições foram confirmados. A reconstrução continua parcial. A equivalência integral permanece sem comprovação.

## Diferença identificada

Na comparação ARM64 de `wma_validate_txrx_chain_mask`, a v9 processava também os identificadores específicos de banda 72 a 75. O original analisado trata os identificadores genéricos 1 e 2 nesse caminho. Em 792 cenários sintéticos, a v9 coincidiu em 612. Houve 82 diferenças de retorno e 98 diferenças apenas nas chamadas observadas.

A [correção experimental](../references/nx809j-qcacld3/chain-mask-zte-experimental.patch) limita esse caminho aos identificadores genéricos. A [v10](../validation/qcacld3-chain-v10-chain-mask.json) coincidiu em 792/792 cenários. Os serviços de registro e de verificação de faixa foram simulados. Os deslocamentos de estruturas foram inferidos do binário original. A [comparação v9](../validation/qcacld3-eht-v9-chain-mask.json) guarda exemplos por identificador.

Os chamadores encontrados na fonte preparada usam os identificadores genéricos. O efeito da diferença em uma conexão real não foi demonstrado. A alteração foi inferida do módulo original, sem acesso à fonte exata da ZTE.

## Compilação e verificação

O [registro v10](../validation/qcacld3-chain-v10-build.json) contém os hashes, o certificado público e o perfil herdado da [v9](qcacld3-eht-security-v9.md). A compilação usou Android Clang 12833971, 32 clientes, 32 filtros WoW e DBR de memória grande desativado. O Kbuild não tinha Module.symvers completo e omitiu BTF por falta de vmlinux. A assinatura CMS foi verificada localmente. A chave privada permanece local.

A função EHT coincidiu em [235.008 entradas sintéticas](../validation/qcacld3-chain-v10-eht-security.json). A [emulação de MAC](../validation/qcacld3-chain-v10-device-mac-arm64.json) usou arquivos lidos do aparelho com serviços simulados e omitiu os endereços. A [auditoria de CRC](../validation/wifi-stack-chain-v10-closure.json) não encontrou falhas nas importações selecionadas. A tabela externa é diagnóstica. A [comparação entre builds](../validation/qcacld3-chain-v9-v10-build-comparison.json) encontrou 19.380 de 19.384 entradas de função com bytes brutos iguais. Relocações e comportamento integral não foram comparados.

## Ensaio no aparelho

Com autorização específica, o TWRP verificou slot, mapeamentos, montagens, tamanhos e hashes. Foram gravadas somente `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior conferiu os hashes. O par v9 foi preservado como recuperação e não precisou ser restaurado. O [pré-teste](../validation/qcacld3-chain-v10-image-preflight.json) inclui a reprodução independente das imagens. [Gravação protegida](../tools/write_qcacld3_v10_trial.sh) · [Restauração protegida](../tools/restore_qcacld3_v10_trial.sh)

O Build ID carregado é `731dfd2007507f89086ecdea6cdb37258f6e60f4`. O hash do módulo coincide com a candidata assinada. O kernel aceitou o módulo. A exigência de assinatura e a origem da confiança na chave não foram isoladas. [Resultado no aparelho](../validation/qcacld3-chain-v10-device-result.json)

Em 5745 MHz, o Wi-Fi reconectou após desligar e ligar e respondeu a [20/20 pacotes](../validation/qcacld3-chain-v10-reconnect.json). A [medição de um minuto](../validation/qcacld3-chain-v10-link-stability.json) recebeu 60/60 sem aumento dos contadores de erro ou descarte. A [transferência local](../validation/qcacld3-chain-v10-extended-tcp.json) concluiu 512 MiB em cada sentido, com cerca de 251 e 311 Mbit/s medidos no servidor. O envio inclui efeitos dos buffers de socket.

A [consulta de capacidades](../validation/qcacld3-chain-v10-radio-capabilities.json) registra bandas anunciadas de 2,4, 5 e 6 GHz e modos AP e P2P. Em um ponto de acesso temporário de 2,4 GHz, o telefone conectou em 2437 MHz e respondeu a [30/30 pacotes](../validation/qcacld3-chain-v10-band24.json), sem aumento dos contadores de erro ou descarte. A transferência TCP nesse ponto de acesso não foi concluída. A causa permanece sem confirmação. As conexões anteriores foram restauradas e os perfis temporários removidos. A operação em 6 GHz e nos modos anunciados ainda precisa de testes reais. Suspensão e retomada, consumo prolongado, hotspot, coexistência com Bluetooth, roaming e recuperação de firmware continuam pendentes.

## Reprodução local

O [preparo isolado](../tools/build_qcacld_vendor_limit_full.sh) aceita `NX_QCACLD_CHAIN_MASK_ZTE=1` junto com `NX_QCACLD_EHT_SECURITY_ZTE=1` e o perfil v9. As opções herdadas estão no [registro v9](../validation/qcacld3-eht-v9-build.json). O [teste ARM64](../tools/test_qcacld3_chain_mask_arm64.py) recebe os caminhos do módulo original e da candidata. A opção `--require-match` sinaliza divergências. O [teste de estabilidade](../tools/test_qcacld3_link_stability.py) verifica a identidade carregada antes de enviar pacotes ao gateway local.

## English summary

Signed v10 is live and passed boot, identity, 5 GHz reconnection, stability and local TCP checks. A temporary 2.4 GHz AP passed 30/30 ICMP packets. TCP on that AP remains unverified. Its chain-mask decision matched stock in 792 synthetic cases. Other bands and operating modes remain unverified.
