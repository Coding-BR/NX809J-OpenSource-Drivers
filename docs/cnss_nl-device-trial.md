# cnss_nl · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** O dependente qca_cld3_peach_v2 está ativo.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/cnss_nl-prepared/recovery/`.

Limites do ensaio. O tráfego Wi-Fi e as mensagens netlink permanecem sem teste funcional.

## English

**Boot and identity passed.** O dependente qca_cld3_peach_v2 está ativo.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. O tráfego Wi-Fi e as mensagens netlink permanecem sem teste funcional.

[Resultado / Result](../validation/cnss_nl-device-result.json) · [Gravação / Write log](../validation/cnss_nl-twrp-write.txt) · [Hashes](../validation/cnss_nl-trial-images.json) · [Pré-verificação / Preflight](cnss_nl-image-preflight.md)
