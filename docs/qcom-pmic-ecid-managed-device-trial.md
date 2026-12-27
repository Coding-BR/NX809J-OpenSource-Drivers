# qcom-pmic-ecid · Ensaio no NX809J / NX809J trial

[Português](#português) · [English](#english)

## Português

**Boot, identidade e atributos aprovados.** A variante corrigida Coding-BR está ativa no slot A. O Android concluiu o boot com SELinux enforcing. O hash do módulo e o Build ID carregado coincidem com o candidato.

Os dez atributos ECID mantiveram o formato e os valores da leitura anterior. A comparação foi feita localmente sem publicar identificadores. A leitura do buffer atual do kernel não encontrou os marcadores de erro pesquisados.

### Gravação

O TWRP verificou os blocos, tamanhos, montagem e hashes. A primeira tentativa foi interrompida pela pré-verificação devido a hashes incorretos no script. Nenhuma gravação ocorreu nessa tentativa. Após corrigir o script, foram gravadas somente `vendor_dlkm_a` e `vbmeta_a`. A leitura posterior confirmou os hashes. O boot terminou sem restauração.

O par anterior está em `.build/qcom-pmic-ecid-managed-prepared/recovery/`. A confiança do kernel na chave de assinatura permanece sem comprovação. Os caminhos de falha foram testados em simulação local e continuam sem teste no hardware.

[Resultado](../validation/qcom-pmic-ecid-managed-device-result.json) · [Gravação](../validation/qcom-pmic-ecid-managed-twrp-write.txt) · [Hashes](../validation/qcom-pmic-ecid-managed-trial-images.json) · [Correções](qcom-pmic-ecid-managed-preflight.md)

Para repetir a consulta de identidade e formato

~~~sh
python3 tools/probe_qcom_pmic_ecid_managed_trial.py --adb /caminho/para/adb
~~~

A comparação dos valores anteriores exige um registro privado coletado antes da troca. O registro temporário deste ensaio foi removido após a comparação.

## English

**Boot, identity and attributes passed.** The corrected Coding-BR variant is active on slot A. Android completed boot with SELinux enforcing. The module hash and loaded Build ID match the candidate.

All ten ECID attributes retained their format and values compared with the prior reading. Comparison was local and no identifiers were published. The current kernel log buffer contained none of the searched error markers.

TWRP checked mappings, sizes, mount state and hashes. The first attempt stopped before writing because of incorrect script hashes. After correction, only `vendor_dlkm_a` and `vbmeta_a` were written. Readback matched. Boot completed without rollback. The previous pair remains in the local recovery directory.

Kernel trust in the signing key remains unproven. Failure paths were tested in host simulation and remain untested on hardware. [Post-boot evidence](../validation/qcom-pmic-ecid-managed-device-result.json).
