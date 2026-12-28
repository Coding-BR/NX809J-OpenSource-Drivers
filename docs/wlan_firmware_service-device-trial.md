# wlan_firmware_service · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/wlan_firmware_service-prepared/recovery/`.

Limites do ensaio. Os valores de macros de comprimento máximo dos cabeçalhos não foram confirmados no original. As tabelas e o código em execução foram comparados.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. Os valores de macros de comprimento máximo dos cabeçalhos não foram confirmados no original. As tabelas e o código em execução foram comparados.

[Resultado / Result](../validation/wlan_firmware_service-device-result.json) · [Gravação / Write log](../validation/wlan_firmware_service-twrp-write.txt) · [Hashes](../validation/wlan_firmware_service-trial-images.json) · [Pré-verificação / Preflight](wlan_firmware_service-image-preflight.md)
