# zte_stats_info no NX809J / zte_stats_info on the NX809J

[Validação / Validation](../validation/zte-stats-info-deployment.json) · [Preparação / Preparation](zte-stats-info-image-preflight.md) · [Fonte / Source](../drivers/zte_stats_info/) · [Certificado / Certificate](../validation/certificates/coding-br-stats-info.pem)

## Português

O substituto Coding-BR foi instalado no slot A pelo TWRP em 26 de dezembro de 2026. O Android concluiu o boot. O módulo está `live`, com o Build ID `95a5ed7375ee03c5125d5e2a70d7adc472755bf4`. O SHA-256 do arquivo ativo é `41c018d08e782cf012a2c6145b4a28da60da7dc56e1fdc4b98e3cb393fd153fb`. A assinatura PKCS#7 do arquivo copiado do aparelho foi verificada com o certificado público Coding-BR.

### Teste funcional

A consulta Generic Netlink a `ZTE_TASKSTATS` respondeu para PID e TGID do próprio processo. Ambas as respostas continham versão 10 e 352 bytes. A consulta equivalente havia passado com o original antes da troca. O executável temporário foi removido do aparelho após o teste. O teste cobre essas consultas, sem validar todos os campos, cargas concorrentes ou equivalência completa de ABI.

### Instalação e recuperação

Antes da gravação, o estado de atualização estava `none`. No TWRP foram conferidos slot, mapeamentos, tamanhos, ausência de montagem dos alvos e hashes do par de recuperação. Foram gravadas somente `vendor_dlkm_a` e `vbmeta_a`. Os dois hashes foram verificados antes do reboot. Sensor, IMEM e zlog mantiveram seus hashes. SELinux e verity estavam em enforcing, com estado de boot verificado `orange`.

O par anterior permanece em `.build/stats-prepared/recovery/` no computador. O script local de gravação verificou os hashes antes e depois e tinha restauração do par em caso de falha durante a escrita. Para recuperar após uma falha de boot, use o TWRP com os mapeamentos e hashes novamente conferidos. O módulo não possui rotina de saída.

A chave privada e as imagens não são publicadas. A assinatura Coding-BR identifica a chave local do projeto e não estabelece confiança OEM.

## English

The Coding-BR replacement was installed on slot A through TWRP on December 26, 2026. Android completed boot. The module is live with the Build ID and SHA-256 above. The PKCS#7 signature of the file retrieved from the device was verified with the public Coding-BR certificate.

Generic Netlink queries to `ZTE_TASKSTATS` for the calling process's PID and TGID both returned version 10 and 352 bytes. The same queries passed on the original before replacement. The temporary executable was removed afterward. These tests do not establish every field, concurrent workload or full ABI equivalence.

The update state was `none` before installation. TWRP checks covered the slot, mappings, sizes, unmounted targets and recovery hashes. Only `vendor_dlkm_a` and `vbmeta_a` were written, and both hashes were verified before reboot. Sensor, IMEM and zlog hashes were preserved. SELinux and verity were enforcing, with verified boot state `orange`.

The previous pair remains in the local recovery directory above. The local flash script checked hashes before and after writing and included restoration on a write failure. For a boot failure, use TWRP after rechecking mappings and hashes. The module has no exit routine. Images and private keys are excluded from the repository. Coding-BR identifies the local project key and establishes no OEM trust.
