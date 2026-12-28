# q6_dlkm · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** O módulo de notificações de áudio está ativo sem holders no momento da coleta.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/q6-dlkm-prepared/recovery/`.

Limites do ensaio. A entrega de notificações e a saída de áudio permanecem sem teste.

## English

**Boot and identity passed.** O módulo de notificações de áudio está ativo sem holders no momento da coleta.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A entrega de notificações e a saída de áudio permanecem sem teste.

[Resultado / Result](../validation/q6-dlkm-device-result.json) · [Gravação / Write log](../validation/q6-dlkm-twrp-write.txt) · [Hashes](../validation/q6-dlkm-trial-images.json) · [Pré-verificação / Preflight](q6-dlkm-image-preflight.md)
