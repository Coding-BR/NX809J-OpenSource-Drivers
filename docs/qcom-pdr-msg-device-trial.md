# qcom_pdr_msg · Ensaio no NX809J / NX809J trial

[Português](#português) · [English](#english)

## Português

**Boot, identidade e dependentes aprovados.** O candidato Coding-BR está ativo no slot A. O Android concluiu o boot com SELinux enforcing. O hash do arquivo e o Build ID carregado coincidem com o candidato.

`pdr_interface` e `qcom_pd_mapper` estão ativos e aparecem como dependentes do módulo. O buffer atual do kernel não contém os marcadores de erro pesquisados.

O TWRP conferiu slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas somente `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O boot terminou sem restauração. O par anterior permanece em `.build/qcom-pdr-msg-prepared/recovery/`.

A troca real de mensagens QMI e a recuperação de domínios permanecem sem teste. Nenhuma reinicialização de subsistema foi disparada para este ensaio. A confiança do kernel na chave local permanece sem comprovação.

[Resultado](../validation/qcom-pdr-msg-device-result.json) · [Gravação](../validation/qcom-pdr-msg-twrp-write.txt) · [Hashes](../validation/qcom-pdr-msg-trial-images.json) · [Reconstrução](qcom-pdr-msg-reconstruction.md)

Consulta somente leitura

~~~sh
python3 tools/probe_qcom_pdr_msg_trial.py --mode trial --adb /caminho/para/adb
~~~

## English

**Boot, identity and consumers passed.** The Coding-BR candidate is live on slot A. Android completed boot with SELinux enforcing. The file hash and loaded Build ID match the candidate.

`pdr_interface` and `qcom_pd_mapper` are live and hold references to the module. The current kernel log buffer contained none of the searched error markers.

TWRP checked mappings, sizes, mount state and hashes. Only `vendor_dlkm_a` and `vbmeta_a` were written. Readback matched both hashes. Boot completed without rollback. The previous pair remains in the local recovery directory.

Actual QMI transactions and domain recovery remain untested. No subsystem restart was triggered. Kernel trust in the local signing key remains unproven.
