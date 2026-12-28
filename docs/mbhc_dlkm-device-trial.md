# mbhc_dlkm · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados. Os três consumidores WCD permanecem vinculados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/mbhc_dlkm-prepared/recovery/`.

Limites do ensaio. A detecção física de acessórios e botões exige teste dedicado.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados. Os três consumidores WCD permanecem vinculados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A detecção física de acessórios e botões exige teste dedicado.

[Resultado / Result](../validation/mbhc_dlkm-device-result.json) · [Gravação / Write log](../validation/mbhc_dlkm-twrp-write.txt) · [Hashes](../validation/mbhc_dlkm-trial-images.json) · [Pré-verificação / Preflight](mbhc_dlkm-image-preflight.md)
