# sdca_registers_dlkm · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** O dependente wcd9378_dlkm está ativo.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/sdca-registers-dlkm-prepared/recovery/`.

Limites do ensaio. A leitura e escrita dos registradores SDCA permanecem sem teste físico.

## English

**Boot and identity passed.** O dependente wcd9378_dlkm está ativo.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A leitura e escrita dos registradores SDCA permanecem sem teste físico.

[Resultado / Result](../validation/sdca-registers-dlkm-device-result.json) · [Gravação / Write log](../validation/sdca-registers-dlkm-twrp-write.txt) · [Hashes](../validation/sdca-registers-dlkm-trial-images.json) · [Pré-verificação / Preflight](sdca-registers-dlkm-image-preflight.md)
