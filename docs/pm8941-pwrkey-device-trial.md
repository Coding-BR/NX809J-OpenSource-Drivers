# pm8941-pwrkey · Ensaio preparado / Prepared trial

## Português

A candidata Coding-BR foi compilada duas vezes com resultado idêntico e assinada localmente. Os 48 CRCs de importação do original e os 13 prefixos KCFI emitidos conferem. Passaram 460 casos simulados. A candidata adiciona limpeza gerenciada de temporizador e trabalho. Há três importações adicionais, e o metadado de dependência `kmparam` difere. O runtime permanece diferente.

O original está ativo e vinculado às duas entradas de plataforma, `pwrkey` e `resin`. A coleta foi somente de leitura. A pré-verificação local conferiu a assinatura, o hashtree, 319 caminhos com metadados iguais e 23 descritores AVB inalterados. Somente o conteúdo do módulo alvo mudou.

**A candidata ainda não foi instalada.** O driver participa da tecla de energia. Um erro pode afetar a tecla, a retomada ou a recuperação física. O teste exige autorização específica para gravar `vendor_dlkm_a` e `vbmeta_a` pelo TWRP, com backup conferido via USB. Após boot, conferir identidade e os dois vínculos. Uma pressão breve na tecla, feita pelo usuário, pode verificar o evento. Não testar pressão longa ou desligamento forçado. Se boot, vínculo ou tecla falhar, restaurar o par anterior pelo TWRP.

## English

Two clean builds produced identical Coding-BR candidates. All 48 stock import CRCs and 13 emitted KCFI prefixes match. 460 simulated cases passed. The candidate adds managed timer and work cleanup. It has three additional imports and differs in `kmparam` dependency metadata. Runtime sections differ.

The original is live and bound to the `pwrkey` and `resin` platform devices. Collection was read-only. Local preflight verified the signature, hashtree, 319 unchanged metadata paths and 23 unchanged AVB descriptors. Only the target module content changed.

**The candidate is uninstalled.** This driver handles the power key. A failure could affect the key, resume or physical recovery. A separately authorized TWRP trial should verify the USB backup, write only the two named partitions and check boot, identity and both bindings. A brief user press can check the event. Do not test long presses or forced shutdown. Restore the previous pair through TWRP if boot, binding or key behavior fails.

## Evidências / Evidence

[Revisão / Review](pm8941-pwrkey-reconstruction.md) · [Assinatura / Signature](../validation/pm8941-pwrkey-signed-trial.json) · [Imagens / Images](../validation/pm8941-pwrkey-image-preflight.json) · [Preparação / Preparation](../tools/prepare_pm8941_pwrkey_trial_image.py) · [Gravação / Write](../tools/write_pm8941_pwrkey_trial.sh) · [Restauração / Recovery](../tools/restore_pm8941_pwrkey_trial.sh) · [Leitura / Read-only probe](../tools/probe_pm8941_pwrkey_device.py)
