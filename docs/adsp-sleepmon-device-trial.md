# adsp_sleepmon · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/adsp-sleepmon-prepared/recovery/`.

Limites do ensaio. Os testes físicos específicos continuam pendentes.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. Os testes físicos específicos continuam pendentes.

[Resultado / Result](../validation/adsp-sleepmon-device-result.json) · [Gravação / Write log](../validation/adsp-sleepmon-twrp-write.txt) · [Hashes](../validation/adsp-sleepmon-trial-images.json) · [Pré-verificação / Preflight](adsp-sleepmon-image-preflight.md)
