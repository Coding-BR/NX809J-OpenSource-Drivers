# cnss_prealloc · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Os dependentes cnss2 e qca_cld3_peach_v2 estão ativos.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/cnss_prealloc-prepared/recovery/`.

Limites do ensaio. A alocação de memória sob carga Wi-Fi permanece sem teste.

## English

**Boot and identity passed.** Os dependentes cnss2 e qca_cld3_peach_v2 estão ativos.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A alocação de memória sob carga Wi-Fi permanece sem teste.

[Resultado / Result](../validation/cnss_prealloc-device-result.json) · [Gravação / Write log](../validation/cnss_prealloc-twrp-write.txt) · [Hashes](../validation/cnss_prealloc-trial-images.json) · [Pré-verificação / Preflight](cnss_prealloc-image-preflight.md)
