# boot_stats physical trial

[Português](#português) · [English](#english)

## Português

**Boot e identidade aprovados.** O candidato `coding-br-boot-stats-1` está ativo no NX809J. O Build ID carregado coincide com o candidato e o arquivo no aparelho tem o SHA-256 esperado. A precisão dos contadores KPI em hardware continua sem confirmação.

O [resultado pós-boot](../validation/boot-stats-device-result.json) registra o slot A, SELinux enforcing, a versão, o Build ID e os hashes. A consulta aos marcadores de erro não encontrou falhas relacionadas. As mensagens KPI não foram encontradas nos logs consultados. O módulo informa srcversion `46984814CB61B739AFD62E1` e taint `O`.

### Gravação e recuperação

Com autorização, o aparelho entrou no TWRP `3.7.1_16-ZTE-SM88XX`. Foram conferidos slot, tamanhos, mapeamentos, permissões de escrita, alvos desmontados e hashes dos pares. A gravação de `vendor_dlkm_a` e `vbmeta_a` terminou com os hashes de leitura iguais aos das imagens de teste. O Android concluiu o boot. Não foi necessária restauração.

O par anterior foi preservado em `.build/boot-stats-trial-images/recovery/`. As imagens de teste ficam em `.build/boot-stats-trial-images/test/`. O [relatório local de imagens](../validation/boot-stats-trial-images.json) registra hashes e verificações. Duas construções produziram arquivos idênticos. Somente `boot_stats.ko` mudou na extração, com os metadados EROFS preservados em 319 caminhos. A verificação AVB preservou chave, parâmetros de rollback e os outros 23 descritores.

A assinatura CMS foi verificada localmente com o [certificado Coding-BR](../certificates/coding-br-boot-stats.pem). O carregamento foi observado com a política atual do aparelho. A confiança do kernel na chave não foi demonstrada separadamente.

### Conferência somente leitura

~~~sh
python3 tools/probe_boot_stats_trial.py --adb /caminho/para/adb --mode trial
~~~

No Termux com root, consulte a identidade

~~~sh
su -c 'cat /sys/module/boot_stats/version'
su -c 'cat /sys/module/boot_stats/srcversion'
~~~

O [pré-teste](../validation/boot-stats-preflight.json) registra o estado anterior. O [preparador de imagens](../tools/prepare_boot_stats_image.py) trabalha no computador e exige as ferramentas AVB/EROFS e a chave AVB local correspondente. Chaves privadas não são publicadas. Uma nova gravação exige autorização e nova verificação do TWRP, das partições e do par de recuperação.

## English

**Boot and identity passed.** The `coding-br-boot-stats-1` candidate is live on the NX809J. The loaded Build ID and on-device file hash match the candidate. The queried error markers showed no failures. KPI messages were unavailable in the queried logs, so physical counter accuracy remains unverified.

The authorized trial wrote `vendor_dlkm_a` and `vbmeta_a` in TWRP after checking mappings, sizes, mount state and hashes. Both partition hashes matched the test images. Android boot completed with SELinux enforcing. No rollback was required. The [post-boot report](../validation/boot-stats-device-result.json) records the evidence.

The previous pair remains in the local recovery directory. The [image report](../validation/boot-stats-trial-images.json) records the reproducible images and AVB checks. The kernel loaded the signed module under the current device policy. Trust in the project key was not independently established. Full hardware equivalence remains unverified.
