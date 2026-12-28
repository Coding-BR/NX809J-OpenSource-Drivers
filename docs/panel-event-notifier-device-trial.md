# panel_event_notifier · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Os cinco dependentes estão ativos e o hash do arquivo coincide com o candidato.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/panel-event-notifier-prepared/recovery/`.

Limites do ensaio. A entrega real de eventos do painel permanece sem teste.

## English

**Boot and identity passed.** Os cinco dependentes estão ativos e o hash do arquivo coincide com o candidato.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A entrega real de eventos do painel permanece sem teste.

[Resultado / Result](../validation/panel-event-notifier-device-result.json) · [Gravação / Write log](../validation/panel-event-notifier-twrp-write.txt) · [Hashes](../validation/panel-event-notifier-trial-images.json) · [Pré-verificação / Preflight](panel-event-notifier-image-preflight.md)
