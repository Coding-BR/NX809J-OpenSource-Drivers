# qcom_pil_info · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/qcom-pil-info-prepared/recovery/`.

Limites do ensaio. O contrato de firmware e a árvore de dispositivos continuam sem teste dedicado.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. O contrato de firmware e a árvore de dispositivos continuam sem teste dedicado.

[Resultado / Result](../validation/qcom-pil-info-device-result.json) · [Gravação / Write log](../validation/qcom-pil-info-twrp-write.txt) · [Hashes](../validation/qcom-pil-info-trial-images.json) · [Pré-verificação / Preflight](qcom-pil-info-image-preflight.md)
