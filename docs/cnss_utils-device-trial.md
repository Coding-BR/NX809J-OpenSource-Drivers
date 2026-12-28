# cnss_utils · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados. Os consumidores btpower, cnss2 e qca_cld3_peach_v2 permaneceram vinculados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/cnss_utils-prepared/recovery/`.

Limites do ensaio. As operações de rádio e os eventos de firmware não foram exercitados de forma dedicada.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados. Os consumidores btpower, cnss2 e qca_cld3_peach_v2 permaneceram vinculados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. As operações de rádio e os eventos de firmware não foram exercitados de forma dedicada.

[Resultado / Result](../validation/cnss_utils-device-result.json) · [Gravação / Write log](../validation/cnss_utils-twrp-write.txt) · [Hashes](../validation/cnss_utils-trial-images.json) · [Pré-verificação / Preflight](cnss_utils-image-preflight.md)
