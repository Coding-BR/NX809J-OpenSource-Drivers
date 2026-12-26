# zlog_common no NX809J / zlog_common on the NX809J

> [Notificação / Notification](zlog-common-notification-test.md) e [concorrência e entrega / concurrency and delivery](zlog-common-concurrency-delivery.md) aprovadas posteriormente / passed subsequently.

[Registro de implantação / Deployment record](../validation/zlog-common-deployment.json) · [Checagem ao vivo / Live check](../validation/zlog-common-live-device-check.json) · [Certificado público / Public certificate](../validation/certificates/coding-br-zlog-common.pem) · [Preparação / Preflight](zlog-common-kernel-preflight.md)

## Português

**O substituto Coding-BR está ativo no slot A.** O Android concluiu o boot, a identidade em execução corresponde ao candidato e a sonda funcional passou no kernel real. A equivalência integral continua sem comprovação.

### Evidências

- SHA-256 do módulo assinado `2fff0a615a91c0c4a2cca94a7d395bb557d25cb1560e1e4bbb494ed13553a9da`.
- Build ID em execução `0d539d285eb94d7916833f660e2311f0d63bf26c`.
- O certificado público identifica Coding-BR. A assinatura CMS foi verificada localmente. O certificado é autoassinado e não estabelece confiança OEM.
- Os hashes de `vendor_dlkm_a` e `vbmeta_a` coincidem com o par de teste. O Android informou SELinux e verity em enforcing e verified boot orange.
- Sete dependentes estavam ativos. Neste boot apareceu `zte_fingerprint` no lugar de `fp_goodix`. A [auditoria da variante](../validation/zlog-common-fingerprint-variant-audit.json) conferiu os quatro CRCs importados e o descritor de registro dessa variante.
- A sonda registrou um cliente exclusivo, conferiu o registro duplicado, gravou e conferiu uma mensagem, reiniciou o buffer e chamou a remoção. O kernel registrou `Coding-BR zlog smoke: PASS register/record/reset/unregister`. A sonda foi descarregada e o arquivo temporário removido.

### Gravação e recuperação

O TWRP confirmou slot, mapeamentos, tamanhos, alvos desmontados e hashes dos backups antes da gravação. Foram gravadas somente `vendor_dlkm_a` e `vbmeta_a`. Os hashes de ambas foram conferidos antes de reiniciar. O par anterior permanece em `.build/zlog-common-image/recovery/` no computador. O par instalado está em `.build/zlog-common-image/test/`.

Em caso de regressão, entre no TWRP e confira novamente o slot e os mapeamentos. A restauração deve usar o par anterior correspondente e verificar os dois hashes antes do reboot. Imagens e chaves privadas não são publicadas.

### Limites

A sonda não dispara notificações nem consome a fila compartilhada. Não foi feito teste físico de cada consumidor, de concorrência no kernel ou de todos os caminhos de erro. Os CRCs exportados foram copiados para uma ponte experimental de metadados. A aprovação da sonda e do boot não comprova equivalência de 100%.

Para repetir a checagem de identidade somente leitura

~~~sh
python3 tools/verify_zlog_common_device.py --adb /caminho/para/adb \
  --expected candidate --partition-hashes
~~~

## English

**The Coding-BR replacement is live on slot A.** Android boot completed, the runtime Build ID matched the candidate and the functional smoke test passed in the real kernel. Full equivalence remains unproven.

The module hash, Build ID, certificate fingerprint, image hashes and test results are in the linked record. Seven holders were active. This boot used `zte_fingerprint` in place of `fp_goodix`. Its imported CRCs and registration descriptor were checked separately.

The temporary smoke module checked private-client registration, duplicate registration, recording and reset, then called unregister. It was unloaded and its temporary file removed. It did not notify consumers or read the shared queue.

TWRP verified the target mappings, sizes, unmounted state and backup hashes. Only the authorized slot-A image pair was written. Both partition hashes were checked before reboot. The previous matching pair remains on the host under `.build/zlog-common-image/recovery/`. Recovery requires checking the current slot and mappings and verifying both restored hashes before reboot.

The successful boot and smoke test cover the tested paths. Physical consumer behavior, kernel concurrency, notifications and all error paths remain unverified. The export CRC bridge is an experimental metadata override. The read-only command above checks identity and partition hashes.
