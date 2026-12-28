# qcom_pd_mapper · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** O módulo e o registro do driver auxiliar estão presentes.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/qcom-pd-mapper-prepared/recovery/`.

Limites do ensaio. A comunicação com os domínios de proteção não foi exercitada.

## English

**Boot and identity passed.** O módulo e o registro do driver auxiliar estão presentes.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A comunicação com os domínios de proteção não foi exercitada.

[Resultado / Result](../validation/qcom-pd-mapper-device-result.json) · [Gravação / Write log](../validation/qcom-pd-mapper-twrp-write.txt) · [Hashes](../validation/qcom-pd-mapper-trial-images.json) · [Pré-verificação / Preflight](qcom-pd-mapper-image-preflight.md)
