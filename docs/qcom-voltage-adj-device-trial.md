# qcom_voltage_adj · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/qcom-voltage-adj-prepared/recovery/`.

Limites do ensaio. A resposta de ajuste de tensão sob carga exige teste dedicado.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A resposta de ajuste de tensão sob carga exige teste dedicado.

[Resultado / Result](../validation/qcom-voltage-adj-device-result.json) · [Gravação / Write log](../validation/qcom-voltage-adj-twrp-write.txt) · [Hashes](../validation/qcom-voltage-adj-trial-images.json) · [Pré-verificação / Preflight](qcom-voltage-adj-image-preflight.md)
