# bt_fm_swr · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/bt_fm_swr-prepared/recovery/`.

Limites do ensaio. A equivalência funcional integral exige testes específicos.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A equivalência funcional integral exige testes específicos.

[Resultado / Result](../validation/bt_fm_swr-device-result.json) · [Gravação / Write log](../validation/bt_fm_swr-twrp-write.txt) · [Hashes](../validation/bt_fm_swr-trial-images.json) · [Pré-verificação / Preflight](bt_fm_swr-image-preflight.md)
