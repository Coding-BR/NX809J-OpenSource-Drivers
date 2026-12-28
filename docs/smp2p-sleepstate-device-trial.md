# smp2p_sleepstate · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/smp2p-sleepstate-prepared/recovery/`.

Limites do ensaio. O contrato de memória compartilhada com o firmware permanece sem verificação independente.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. O contrato de memória compartilhada com o firmware permanece sem verificação independente.

[Resultado / Result](../validation/smp2p-sleepstate-device-result.json) · [Gravação / Write log](../validation/smp2p-sleepstate-twrp-write.txt) · [Hashes](../validation/smp2p-sleepstate-trial-images.json) · [Pré-verificação / Preflight](smp2p-sleepstate-image-preflight.md)
