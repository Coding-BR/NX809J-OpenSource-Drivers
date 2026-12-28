# smartpa_stat_dlkm · Ensaio no NX809J / NX809J trial

[Português](#português) · [English](#english)

## Português

**Boot, identidade e status aprovados.** O módulo Coding-BR está ativo no slot A. O Android concluiu o boot com SELinux enforcing. O hash do arquivo e o Build ID carregado coincidem com o candidato. O Build ID é `5a50de8be59a2d3df93bcd0765e8a2214917bd8a`.

O TWRP conferiu o slot, os mapeamentos, os tamanhos, a montagem e os hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O boot terminou sem restauração. O par anterior permanece em `.build/smartpa-stat-dlkm-prepared/recovery/`.

`aw882xx_dlkm` está ativo e consta como dependente. A leitura de `/proc/driver/smarttest` retornou `1`, indicando contadores positivos e iguais. A saída física de áudio permanece sem teste. A confiança do kernel na chave local não foi comprovada independentemente.

[Resultado](../validation/smartpa-stat-dlkm-device-result.json) · [Gravação](../validation/smartpa-stat-dlkm-twrp-write.txt) · [Hashes](../validation/smartpa-stat-dlkm-trial-images.json) · [Reconstrução](smartpa-stat-dlkm-reconstruction.md)

Consulta somente leitura

~~~sh
python3 tools/probe_smartpa_stat_dlkm_trial.py --mode trial --adb /caminho/para/adb
~~~

## English

**Boot, identity and status passed.** The Coding-BR module is live on slot A. Android completed boot with SELinux enforcing. The file hash and loaded Build ID match the candidate. The Build ID is `5a50de8be59a2d3df93bcd0765e8a2214917bd8a`.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched both hashes. Boot completed without rollback. The previous pair remains in the local recovery directory.

`aw882xx_dlkm` is live and holds a reference. Reading `/proc/driver/smarttest` returned `1`, indicating positive and equal counters. Physical audio output remains untested. Kernel trust in the local key was not independently established.

[Result](../validation/smartpa-stat-dlkm-device-result.json) · [Write log](../validation/smartpa-stat-dlkm-twrp-write.txt) · [Hashes](../validation/smartpa-stat-dlkm-trial-images.json) · [Reconstruction](smartpa-stat-dlkm-reconstruction.md)
