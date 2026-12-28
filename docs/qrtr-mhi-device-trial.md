# qrtr-mhi · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/qrtr-mhi-prepared/recovery/`.

Limites do ensaio. O transporte MHI sob carga exige teste dedicado.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. O transporte MHI sob carga exige teste dedicado.

[Resultado / Result](../validation/qrtr-mhi-device-result.json) · [Gravação / Write log](../validation/qrtr-mhi-twrp-write.txt) · [Hashes](../validation/qrtr-mhi-trial-images.json) · [Pré-verificação / Preflight](qrtr-mhi-image-preflight.md)
