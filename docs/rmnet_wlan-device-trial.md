# rmnet_wlan · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados. A assinatura foi aplicada após remover informações de depuração.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/rmnet_wlan-prepared/recovery/`.

Limites do ensaio. O caminho WLAN sob tráfego exige teste dedicado.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados. A assinatura foi aplicada após remover informações de depuração.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. O caminho WLAN sob tráfego exige teste dedicado.

[Resultado / Result](../validation/rmnet_wlan-device-result.json) · [Gravação / Write log](../validation/rmnet_wlan-twrp-write.txt) · [Hashes](../validation/rmnet_wlan-trial-images.json) · [Pré-verificação / Preflight](rmnet_wlan-image-preflight.md)
