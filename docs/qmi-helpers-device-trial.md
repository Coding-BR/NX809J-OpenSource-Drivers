# qmi_helpers · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Os 18 dependentes QMI estão ativos.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/qmi-helpers-prepared/recovery/`.

Limites do ensaio. A comunicação QMI real e a concorrência permanecem sem teste.

## English

**Boot and identity passed.** Os 18 dependentes QMI estão ativos.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A comunicação QMI real e a concorrência permanecem sem teste.

[Resultado / Result](../validation/qmi-helpers-device-result.json) · [Gravação / Write log](../validation/qmi-helpers-twrp-write.txt) · [Hashes](../validation/qmi-helpers-trial-images.json) · [Pré-verificação / Preflight](qmi-helpers-image-preflight.md)
