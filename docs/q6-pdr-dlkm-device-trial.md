# q6_pdr_dlkm · Ensaio no NX809J / NX809J trial

[Português](#português) · [English](#english)

## Português

**Boot, identidade e dependente aprovados.** O módulo Coding-BR está ativo no slot A. O Android concluiu o boot com SELinux enforcing. O hash do arquivo e o Build ID carregado coincidem com o candidato.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O boot terminou sem restauração. O par anterior permanece em `.build/q6-pdr-dlkm-prepared/recovery/`.

`q6_notifier_dlkm` está ativo e consta como dependente. O buffer atual do kernel não apresentou os marcadores de erro pesquisados. A recuperação do domínio de áudio e as transações PDR reais permanecem sem teste. Nenhum reinício do DSP foi disparado.

[Resultado](../validation/q6-pdr-dlkm-device-result.json) · [Gravação](../validation/q6-pdr-dlkm-twrp-write.txt) · [Hashes](../validation/q6-pdr-dlkm-trial-images.json)

~~~sh
python3 tools/probe_q6_pdr_dlkm_trial.py --mode trial --adb /caminho/para/adb
~~~

## English

**Boot, identity and consumer passed.** The Coding-BR module is live on slot A. Android completed boot with SELinux enforcing. The file hash and loaded Build ID match the candidate.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched both hashes. Boot completed without rollback. The previous pair remains in the local recovery directory.

`q6_notifier_dlkm` is live and holds a reference. The current kernel buffer contained none of the searched error markers. Audio domain recovery and real PDR transactions remain untested. No DSP restart was triggered.

[Result](../validation/q6-pdr-dlkm-device-result.json) · [Write log](../validation/q6-pdr-dlkm-twrp-write.txt) · [Hashes](../validation/q6-pdr-dlkm-trial-images.json)
