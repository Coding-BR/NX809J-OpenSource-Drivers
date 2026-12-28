# qcom_cache_allocation · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/qcom-cache-allocation-prepared/recovery/`.

Limites do ensaio. A equivalência funcional integral exige testes específicos.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A equivalência funcional integral exige testes específicos.

[Resultado / Result](../validation/qcom-cache-allocation-device-result.json) · [Gravação / Write log](../validation/qcom-cache-allocation-twrp-write.txt) · [Hashes](../validation/qcom-cache-allocation-trial-images.json) · [Pré-verificação / Preflight](qcom-cache-allocation-image-preflight.md)
