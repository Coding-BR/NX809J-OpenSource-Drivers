# governor_msm_adreno_ro · Ensaio no NX809J / NX809J trial

[Português](#português) · [English](#english)

## Português

**Boot e identidade aprovados.** O módulo Coding-BR está live no slot A. O Android concluiu o boot com SELinux enforcing. O hash do arquivo e o Build ID carregado coincidem com o candidato. O Build ID é `80799ee70cdc51a21f15c3db80658ee015636668`.

O TWRP verificou o slot, os mapeamentos, os tamanhos, a montagem e os hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O boot terminou sem restauração. O par anterior permanece em `.build/governor-adreno-ro-prepared/recovery/`.

O dispositivo devfreq da GPU e a saída de displays do SurfaceFlinger estavam disponíveis. O arquivo de governador da GPU permaneceu indisponível para leitura. O registro independente do governador, a política efetivamente usada e o comportamento da frequência da GPU continuam sem confirmação. A sonda não disparou carga na GPU. A confiança do kernel na chave local não foi comprovada independentemente.

[Resultado](../validation/governor-msm-adreno-ro-device-result.json) · [Gravação](../validation/governor-msm-adreno-ro-twrp-write.txt) · [Hashes](../validation/governor-msm-adreno-ro-trial-images.json) · [Reconstrução](governor-msm-adreno-ro-reconstruction.md)

Consulta somente leitura

~~~sh
python3 tools/probe_governor_msm_adreno_ro_trial.py --mode trial --adb /caminho/para/adb
~~~

## English

**Boot and identity passed.** The Coding-BR module is live on slot A. Android completed boot with SELinux enforcing. The file hash and loaded Build ID match the candidate. The Build ID is `80799ee70cdc51a21f15c3db80658ee015636668`.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched both hashes. Boot completed without rollback. The previous pair remains in the local recovery directory.

The GPU devfreq device and SurfaceFlinger display inventory were available. The GPU governor file remained unavailable for reading. Independent governor registration, the policy in use and GPU frequency behavior remain unconfirmed. The probe triggered no GPU workload. Kernel trust in the local key was not independently established.

[Result](../validation/governor-msm-adreno-ro-device-result.json) · [Write log](../validation/governor-msm-adreno-ro-twrp-write.txt) · [Hashes](../validation/governor-msm-adreno-ro-trial-images.json) · [Reconstruction](governor-msm-adreno-ro-reconstruction.md)
