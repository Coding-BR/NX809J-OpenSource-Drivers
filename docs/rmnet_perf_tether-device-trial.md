# rmnet_perf_tether · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Identidade Coding-BR e boot confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/rmnet_perf_tether-prepared/recovery/`.

Limites do ensaio. O caminho de desempenho de rede não foi medido sob tráfego.

## English

**Boot and identity passed.** Identidade Coding-BR e boot confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. O caminho de desempenho de rede não foi medido sob tráfego.

[Resultado / Result](../validation/rmnet_perf_tether-device-result.json) · [Gravação / Write log](../validation/rmnet_perf_tether-twrp-write.txt) · [Hashes](../validation/rmnet_perf_tether-trial-images.json) · [Pré-verificação / Preflight](rmnet_perf_tether-image-preflight.md)
