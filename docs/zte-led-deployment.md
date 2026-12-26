# zte_led · Ensaio e restauração / Trial and rollback

Ensaio anterior. Veja o [resultado da v2 / v2 result](zte-led-deployment-v2.md).

[Dados / Data](../validation/zte-led-deployment.json) · [Preparação / Preparation](zte-led-image-preflight.md) · [Revisão / Review](zte-led-review.md)

## Português

O candidato Coding-BR foi gravado com autorização no slot A do NX809J. O Android iniciou com SELinux enforcing. O módulo estava ativo e o dispositivo I²C `5-006a` estava vinculado a `zte_led`. A assinatura CMS do arquivo foi verificada localmente com o certificado do projeto. A imposição de assinatura de módulos estava desativada (`N`), portanto o boot não comprova confiança do kernel nessa chave.

Os efeitos RGB falharam. O log do kernel mostrou tentativas de escrita I²C, reset do controlador, falha de E/S na pré-verificação do firmware com programação ignorada e erro `-22` na aplicação de configurações. A causa exata segue em investigação. A programação de flash estava desabilitada. Não foi executado teste manual de brilho.

Com autorização, o par anterior foi restaurado pelo TWRP. Os hashes de ambas as partições foram conferidos antes do reinício. O Android voltou a concluir o boot no slot A. A leitura posterior confirmou o módulo anterior, seu Build ID, os hashes das partições e o vínculo `5-006a -> aw22xxx_led`. Esse par inclui as alterações anteriores do projeto. O usuário confirmou que a luz voltou a funcionar após a restauração.

O candidato LED permanece experimental e não deve ser contado como driver Coding-BR ativo. Uma correção local está em [investigação e teste simulado](zte-led-wake-fix.md). Uma nova tentativa exige revisão e autorização específica para gravação.

## English

The Coding-BR candidate was installed with authorization on NX809J slot A. Android booted with SELinux enforcing. The module was live and I²C device `5-006a` was bound to `zte_led`. The file's CMS signature was verified locally with the project certificate. Module signature enforcement was `N`, so boot does not establish kernel trust in the key.

RGB effects failed. Kernel logs showed I²C write retries, a controller reset, firmware precheck I/O failure with programming skipped, and error `-22` when applying configurations. The exact cause remains under investigation. Flash programming was disabled. No manual brightness test was performed.

With authorization, the previous pair was restored through TWRP. Both partition hashes were verified before reboot. Android completed boot on slot A. Read-only checks confirmed the previous module, its Build ID, partition hashes and binding `5-006a -> aw22xxx_led`. The pair includes earlier project changes. The user confirmed the light works after restoration.

The LED candidate remains experimental and is excluded from active Coding-BR drivers. A [local fix and simulated test](zte-led-wake-fix.md) are available. A new attempt requires review and specific authorization for partition writes.
