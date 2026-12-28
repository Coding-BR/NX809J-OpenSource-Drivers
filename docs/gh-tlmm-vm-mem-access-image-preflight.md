# gh_tlmm_vm_mem_access · Pré-verificação / Image preflight

> [Ensaio posterior / Subsequent trial](gh-tlmm-vm-mem-access-device-trial.md) confirmou boot e identidade. / Boot and identity passed.

## Português

A imagem local passou na verificação da assinatura, AVB, conteúdo e metadados. Somente `gh_tlmm_vm_mem_access.ko` foi substituído. O aparelho estava no slot A com o original ativo e sem atualização em andamento.

O par de teste e o par anterior estão em `.build/gh-tlmm-vm-mem-access-prepared/test/` e `.build/gh-tlmm-vm-mem-access-prepared/recovery/`. Os hashes constam na [pré-verificação](../validation/gh-tlmm-vm-mem-access-image-preflight.json). A aceitação pelo kernel e o comportamento físico exigem ensaio no aparelho.

## English

The local image passed signature, AVB, content and metadata checks. Only `gh_tlmm_vm_mem_access.ko` was replaced. The device was on slot A with the original live and no update in progress.

The test and previous pairs are in `.build/gh-tlmm-vm-mem-access-prepared/test/` and `.build/gh-tlmm-vm-mem-access-prepared/recovery/`. The [preflight](../validation/gh-tlmm-vm-mem-access-image-preflight.json) records the hashes. Kernel acceptance and physical behavior require a device trial.

[Auditoria / Audit](../validation/gh-tlmm-vm-mem-access-candidate.json) · [Preparador / Preparer](../tools/prepare_gh_tlmm_vm_mem_access_image.py) · [Sonda / Probe](../tools/probe_gh_tlmm_vm_mem_access_trial.py)
