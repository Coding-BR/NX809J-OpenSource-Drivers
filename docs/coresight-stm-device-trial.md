# coresight-stm · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/coresight-stm-prepared/recovery/`.

Limites do ensaio. Os testes físicos específicos continuam pendentes.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. Os testes físicos específicos continuam pendentes.

[Resultado / Result](../validation/coresight-stm-device-result.json) · [Gravação / Write log](../validation/coresight-stm-twrp-write.txt) · [Hashes](../validation/coresight-stm-trial-images.json) · [Pré-verificação / Preflight](coresight-stm-image-preflight.md)
