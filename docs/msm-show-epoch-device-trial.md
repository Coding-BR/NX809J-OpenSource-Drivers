# msm_show_epoch · Ensaio físico

[Português](#português) · [English](#english)

## Português

**Boot e identidade aprovados.** O candidato `coding-br-show-epoch-1` está ativo no NX809J. O Build ID carregado e o hash do arquivo conferem. A precisão dos registros de suspensão e retomada continua sem comprovação em hardware.

O [resultado pós-boot](../validation/msm-show-epoch-device-result.json) registra SELinux enforcing, slot A e os hashes. O módulo informa srcversion `9294119DF648FD3DFDAF30D` e aparece como permanente. As mensagens dos hooks não foram encontradas nos logs consultados. A ausência de erros nesses logs não comprova que ambos os hooks foram registrados.

### Gravação e recuperação

Com autorização, o aparelho entrou no TWRP `3.7.1_16-ZTE-SM88XX`. Slot, mapeamentos, tamanhos, permissões, alvos desmontados e hashes foram conferidos. As partições `vendor_dlkm_a` e `vbmeta_a` foram gravadas e seus hashes verificados. O Android iniciou sem necessidade de restauração.

O par anterior permanece em `.build/msm-show-epoch-trial-images/recovery/` no computador. O par de teste fica em `.build/msm-show-epoch-trial-images/test/`. O [relatório de imagens](../validation/msm-show-epoch-trial-images.json) registra as verificações locais. Duas construções geraram imagens idênticas, com apenas o módulo alvo alterado na extração.

O candidato registra callbacks permanentes. Uma falha no segundo registro pode deixar apenas o primeiro ativo. A reversão exige restaurar o par anterior pelo TWRP e reiniciar. Para validar os hooks, ainda é necessário observar as mensagens em ciclos normais de suspensão e retomada.

### Consulta somente leitura

~~~sh
python3 tools/probe_msm_show_epoch_trial.py --adb /caminho/para/adb --mode trial
~~~

No Termux com root

~~~sh
su -c 'cat /sys/module/msm_show_epoch/version'
~~~

## English

**Boot and identity passed.** The `coding-br-show-epoch-1` candidate is live on the NX809J. The loaded Build ID and file hash match. Physical suspend/resume hook behavior remains unverified. No hook messages were found in the queried logs.

The authorized trial wrote `vendor_dlkm_a` and `vbmeta_a` in TWRP after verifying mappings, sizes, mount state and hashes. Both written hashes matched. Android booted with SELinux enforcing. No rollback was required. The [post-boot report](../validation/msm-show-epoch-device-result.json) records the evidence.

The previous image pair remains in the local recovery directory. The module is permanent and requires a recovery restore and reboot for reversal. Observe normal suspend/resume messages to establish hook behavior.
