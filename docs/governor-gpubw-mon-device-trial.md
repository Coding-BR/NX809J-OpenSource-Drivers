# governor_gpubw_mon · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** O governador está ativo sem holders no momento da coleta.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/governor-gpubw-mon-prepared/recovery/`.

Limites do ensaio. A votação de largura de banda da GPU permanece sem teste funcional.

## English

**Boot and identity passed.** O governador está ativo sem holders no momento da coleta.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A votação de largura de banda da GPU permanece sem teste funcional.

[Resultado / Result](../validation/governor-gpubw-mon-device-result.json) · [Gravação / Write log](../validation/governor-gpubw-mon-twrp-write.txt) · [Hashes](../validation/governor-gpubw-mon-trial-images.json) · [Pré-verificação / Preflight](governor-gpubw-mon-image-preflight.md)
