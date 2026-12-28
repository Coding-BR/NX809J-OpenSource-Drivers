# gh_tlmm_vm_mem_access · Ensaio no NX809J / NX809J trial

## Português

**Boot e identidade aprovados.** Boot e identidade Coding-BR confirmados.

O TWRP verificou slot, mapeamentos, tamanhos, montagem e hashes. Foram gravadas `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O Android concluiu o boot com SELinux enforcing. O par anterior permanece em `.build/gh-tlmm-vm-mem-access-prepared/recovery/`.

Limites do ensaio. A equivalência funcional integral exige testes específicos.

## English

**Boot and identity passed.** Boot e identidade Coding-BR confirmados.

TWRP checked the slot, mappings, sizes, mount state and hashes. It wrote `vendor_dlkm_a` and `vbmeta_a`. Readback matched the hashes. Android completed boot with SELinux enforcing. The previous pair remains in the local recovery directory.

Trial limitations. A equivalência funcional integral exige testes específicos.

[Resultado / Result](../validation/gh-tlmm-vm-mem-access-device-result.json) · [Gravação / Write log](../validation/gh-tlmm-vm-mem-access-twrp-write.txt) · [Hashes](../validation/gh-tlmm-vm-mem-access-trial-images.json) · [Pré-verificação / Preflight](gh-tlmm-vm-mem-access-image-preflight.md)
