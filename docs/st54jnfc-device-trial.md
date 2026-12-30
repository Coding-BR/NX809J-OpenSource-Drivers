# st54jnfc · Ensaio no aparelho / Device trial

## Português

A candidata foi compilada duas vezes com resultado idêntico usando Android Clang r536225 build 12833971. A assinatura local Coding-BR e as imagens passaram na pré-verificação. **O módulo Coding-BR está ativo e vinculado.** A coleta anterior somente de leitura confirmou o original e os hashes de recuperação. O ensaio autorizado conferiu as duas partições após o boot.

Os 54 CRCs de importação compartilhados coincidem. O original tem 58 importações e a candidata 55. As diferenças incluem registro, operações de GPIO, remoção de atributo e cópia de dados de usuário. A limpeza da candidata usa recursos gerenciados pelo dispositivo. O runtime e o `vermagic` diferem. Os 14.808 casos ARM64 simulados passaram. Os CRCs dos três símbolos de log usados conferem no provedor da imagem atual.

A pré-verificação conferiu a assinatura CMS, o hashtree, 319 caminhos com metadados iguais e 23 descritores AVB inalterados. Apenas o módulo alvo mudou. As imagens e a chave privada permanecem locais em `.build/st54jnfc-prepared/` e `.build/st54jnfc-signed-trial/`.

O ensaio exige autorização específica para gravar `vendor_dlkm_a` e `vbmeta_a` pelo TWRP e reiniciar. Se o boot ou o vínculo falhar, o par anterior deve ser restaurado pelo TWRP. Há risco de falha de boot e recuperação manual. O teste de identidade e vínculo não comprova comunicação NFC, interrupções ou suspensão. Uma transação NFC de teste requer uma etiqueta compatível.

## English

Two clean builds with Android Clang r536225 build 12833971 were identical. The local Coding-BR signature and images passed preflight. **The Coding-BR module is active and bound.** Prior read-only checks confirmed the original and recovery hashes. The authorized trial verified both partitions after boot.

All 54 shared import CRCs match. Stock has 58 imports and the candidate has 55. Differences include logging, GPIO operations, attribute removal and user copying. Candidate cleanup uses device-managed resources. Runtime and vermagic differ. All 14,808 simulated ARM64 cases passed. Three logging symbols match the provider in the current image.

Preflight verified the CMS signature, hashtree, 319 unchanged metadata paths and 23 unchanged AVB descriptors. Only the target module changed. Images and the private key remain local.

The trial requires specific authorization to write `vendor_dlkm_a` and `vbmeta_a` through TWRP and reboot. Restore the previous pair if boot or binding fails. Boot failure and manual recovery are possible. Identity and binding do not verify NFC transactions, interrupts or suspend. A compatible tag is needed for a physical transaction.

## Evidências / Evidence

[Revisão / Review](st54jnfc-review.md) · [Assinatura / Signature](../validation/st54jnfc-signed-trial.json) · [Pré-verificação / Preflight](../validation/st54jnfc-image-preflight.json) · [Preparação / Preparation](../tools/prepare_st54jnfc_trial_image.py) · [Gravação / Write](../tools/write_st54jnfc_trial.sh) · [Restauração / Recovery](../tools/restore_st54jnfc_trial.sh) · [Leitura / Read-only probe](../tools/probe_st54jnfc_device.py)


## Resultado / Result

O boot terminou com SELinux Enforcing. O Build ID, o hash do módulo e os hashes das partições conferem. O vínculo I2C é `21-0008`. Nenhuma restauração foi necessária. [Resultado](../validation/st54jnfc-device-result.json).

Boot completed with SELinux Enforcing. The Build ID, module hash and partition hashes match. I2C binding is `21-0008`. No restoration was needed. Physical NFC transactions remain unverified.
