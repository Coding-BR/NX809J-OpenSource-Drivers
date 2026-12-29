# cnss2 · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot, identidade e portadora Wi-Fi confirmados após estabilização.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/cnss2-prepared/recovery/`.

Limites do ensaio. A validação cobre a portadora e o carregamento. Suspensão, recuperação e tráfego prolongado permanecem sem teste.

## English

**Boot and identity passed.** Boot, identidade e portadora Wi-Fi confirmados após estabilização.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A validação cobre a portadora e o carregamento. Suspensão, recuperação e tráfego prolongado permanecem sem teste.

[Resultado / Result](../validation/cnss2-device-result.json) · [Gravação / Write log](../validation/cnss2-twrp-write.txt) · [Hashes](../validation/cnss2-trial-images.json) · [Pré-verificação / Preflight](cnss2-image-preflight.md)
