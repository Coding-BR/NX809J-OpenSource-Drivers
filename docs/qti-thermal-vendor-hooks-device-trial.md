# qti_thermal_vendor_hooks · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/qti-thermal-vendor-hooks-prepared/recovery/`.

Limites do ensaio. O comportamento físico e a equivalência funcional integral exigem testes específicos.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. O comportamento físico e a equivalência funcional integral exigem testes específicos.

[Resultado / Result](../validation/qti-thermal-vendor-hooks-device-result.json) · [Gravação / Write log](../validation/qti-thermal-vendor-hooks-twrp-write.txt) · [Hashes](../validation/qti-thermal-vendor-hooks-trial-images.json) · [Pré-verificação / Preflight](qti-thermal-vendor-hooks-image-preflight.md)
