# QCACLD3 EHT v9 · Wi-Fi do NX809J

## Estado

A v9 assinada com o certificado de teste Coding-BR foi testada no NX809J. A [v10](qcacld3-chain-mask-v10.md) está ativa atualmente. Boot, identidade e conectividade selecionada em 5 GHz foram verificados. A reconstrução continua parcial. A equivalência integral com o original e a compatibilidade de 100% permanecem sem comprovação.

## Origem e mudança

A base vem da [árvore OnePlus fixada](../references/oneplus-sm8850-qcacld3-137c/manifest.json), com ajustes documentados na [revisão MiCode e ZTE](qcacld3-micode-dp-review.md). A [correção EHT experimental](../references/nx809j-qcacld3/eht-security-zte-experimental.patch) foi inferida do código compilado original. Ela ajusta a decisão para entradas sem elemento RSN. A fonte exata da ZTE não foi identificada.

A [emulação ARM64](../validation/qcacld3-eht-v9-security-emulation.json) comparou 235.008 entradas sintéticas com serviços simulados. A função corrigida coincidiu em todas elas. O conjunto inclui combinações que podem não corresponder a redes reais. O teste não cobre todo o rádio nem valida a política de segurança de um ponto de acesso real.

## Compilação e comparação

A v9 usa o compilador Android 12833971, baseado em r536225, fixado no projeto. A v8 usava o compilador NDK 13624864, que produziu diferenças adicionais de código. O [registro v9](../validation/qcacld3-eht-v9-build.json) contém os hashes e as opções de compilação.

A comparação encontrou [18.287 nomes coincidentes com referências diretas e 929 diferentes ou sem resolução](../validation/qcacld3-eht-v9-full.json). A [triagem de instruções](../validation/qcacld3-eht-v9-instruction-classes.json) identifica 17 diferenças de tamanho. Esses números não medem cobertura funcional. A [auditoria da pilha](../validation/wifi-stack-eht-v9-closure.json) conferiu 595 importações de QCACLD3 e os provedores selecionados sem falhas de CRC. A tabela externa é diagnóstica. O Kbuild não tinha Module.symvers completo e omitiu BTF pela ausência de vmlinux.

## Ensaio no aparelho

Com autorização específica, o TWRP verificou slot, mapeamentos, montagens, tamanhos e hashes. Foram gravadas somente `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior conferiu os hashes. A v8 foi preservada como recuperação e não precisou ser restaurada. [Pré-teste das imagens](../validation/qcacld3-eht-v9-image-preflight.json) · [Gravação protegida](../tools/write_qcacld3_v9_trial.sh) · [Restauração protegida](../tools/restore_qcacld3_v9_trial.sh)

O Android concluiu o boot com SELinux enforcing. O Build ID carregado `ed7559faa8b83cb8368822152ec08e9e41d60013` e o hash do módulo coincidem com a candidata assinada. O kernel aceitou o módulo. A exigência de assinatura e a origem da confiança na chave não foram isoladas. A chave privada permanece local.

Em 5745 MHz, a conexão respondeu a 10/10 pacotes. Após desligar e ligar o Wi-Fi, duas medições estabilizadas receberam 10/10 cada. Uma checagem anterior tentou ler a rota antes de ela estar disponível. O teste TCP local transferiu 512 MiB em cada sentido, com cerca de 223 Mbit/s no envio ao telefone e 264 Mbit/s no recebimento pelo servidor. Os contadores de erros e descartes não aumentaram. [Resultado no aparelho](../validation/qcacld3-eht-v9-device-result.json) · [Transferência](../validation/qcacld3-eht-v9-extended-tcp.json)

A [medição de estabilidade](../validation/qcacld3-eht-v9-link-stability.json) recebeu 60/60 pacotes em 5745 MHz, sem aumento dos contadores de erro ou descarte. A [consulta de capacidades](../validation/qcacld3-eht-v9-radio-capabilities.json) registra as bandas anunciadas. A [v10](qcacld3-chain-mask-v10.md) sucedeu esta versão.

## Trabalho restante

Ainda faltam testes em outras bandas e pontos de acesso, suspensão e retomada, consumo prolongado, hotspot, coexistência com Bluetooth, roaming e recuperação de firmware. As diferenças de código e as dependências de firmware impedem afirmar equivalência integral.

## English summary

Signed v9 was live and passed selected boot, identity, 5 GHz reconnection and local TCP tests. The EHT decision function matched the stock module in 235,008 synthetic cases. Full compatibility remains unproven.
