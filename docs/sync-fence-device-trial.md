# sync_fence · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** O dependente msm_drm está ativo.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/sync-fence-prepared/recovery/`.

Limites do ensaio. A espera por fences e a carga gráfica não foram exercitadas.

## English

**Boot and identity passed.** O dependente msm_drm está ativo.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A espera por fences e a carga gráfica não foram exercitadas.

[Resultado / Result](../validation/sync-fence-device-result.json) · [Gravação / Write log](../validation/sync-fence-twrp-write.txt) · [Hashes](../validation/sync-fence-trial-images.json) · [Pré-verificação / Preflight](sync-fence-image-preflight.md)
