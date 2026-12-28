# rmnet_sch · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** O módulo de filas RMNET está ativo sem holders na coleta.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/rmnet_sch-prepared/recovery/`.

Limites do ensaio. O tráfego e a seleção de filas não foram exercitados.

## English

**Boot and identity passed.** O módulo de filas RMNET está ativo sem holders na coleta.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. O tráfego e a seleção de filas não foram exercitados.

[Resultado / Result](../validation/rmnet_sch-device-result.json) · [Gravação / Write log](../validation/rmnet_sch-twrp-write.txt) · [Hashes](../validation/rmnet_sch-trial-images.json) · [Pré-verificação / Preflight](rmnet_sch-image-preflight.md)
