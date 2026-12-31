# SMCInvoke · ensaio preparado / prepared trial

## Português

O [módulo recompilado](smcinvoke-source-review.md) passou na comparação de 103/103 funções brutas, 82/82 CRCs de importação e 2/2 de exportação. Os 88 marcadores KCFI comparados coincidiram. A [comparação normalizada](../validation/smcinvoke-current-runtime.json) passou nas seções examinadas, considerando números de linha das etiquetas de alocação. Duas compilações anteriores produziram o mesmo SHA-256. A cópia assinada Coding-BR teve a assinatura CMS verificada.

A [sondagem somente de leitura](../validation/smcinvoke-device-preflight.json) confirmou o aparelho no slot A, Android iniciado, SELinux enforcing e os Build IDs dos provedores originais ativos. O módulo original está em uso por câmera, HDCP e SMMU proxy. A classe e o dispositivo de caracteres SMCInvoke existem na versão original.

O [preparo das imagens](../validation/smcinvoke-image-preflight.json) verificou que apenas `smcinvoke_dlkm.ko` muda no conteúdo extraído. Os metadados EROFS foram preservados, e as verificações de assinatura AVB, descritores e árvore de integridade passaram. O par SPS já validado foi preservado localmente para recuperação. A imagem de ensaio mantém o SPS e os demais módulos da base.

A [nova coleta somente de leitura](../validation/smcinvoke-preflight-refresh.json) confirmou novamente o slot A, os hashes das partições, o módulo original e os provedores ativos. Os hashes das imagens locais de teste e recuperação também coincidiram com o registro. / The refreshed read-only check confirmed the active slot, partition hashes, stock module and providers. Local trial and recovery image hashes also matched the record.

Os scripts exigem os argumentos explícitos `--authorized-smcinvoke-trial` e `--authorized-smcinvoke-restore`. Antes de qualquer gravação é necessário conferir os backups e a recuperação no TWRP.

**Aguardando autorização específica.** Nenhuma partição foi gravada neste ensaio. O teste pode afetar boot, câmera, vídeo protegido e serviços seguros. Registro do dispositivo e identidade carregada não comprovam chamadas ao ambiente seguro. Após o boot, a câmera e a reprodução protegida exigem verificações próprias.

O [preparo](../tools/prepare_smcinvoke_trial_image.py) é local. A [sondagem](../tools/probe_smcinvoke_device.py) é somente de leitura. A [gravação](../tools/write_smcinvoke_trial.sh) e a [restauração](../tools/restore_smcinvoke_trial.sh) destinam-se ao TWRP e exigem autorização específica para `vendor_dlkm_a` e `vbmeta_a`, backups conferidos e partições desmontadas.

## English

The [rebuilt module](smcinvoke-source-review.md) matched 103/103 raw functions, 82/82 import CRCs and 2/2 export CRCs. All 88 compared KCFI tags matched. The [normalized comparison](../validation/smcinvoke-current-runtime.json) passed for inspected sections with allocation-tag line numbers accounted for. Two earlier builds produced the same SHA-256. The Coding-BR signed copy passed CMS verification.

The [read-only probe](../validation/smcinvoke-device-preflight.json) confirmed slot A, completed boot, enforcing SELinux and the active stock providers' Build IDs. Camera, HDCP and SMMU proxy hold the original module. The stock SMCInvoke class and character device exist.

The [image preparation](../validation/smcinvoke-image-preflight.json) verified that only `smcinvoke_dlkm.ko` changes in extracted contents. EROFS metadata, AVB signatures, descriptors and the integrity tree passed checks. The validated SPS pair is preserved locally for recovery. The trial image retains SPS and the other modules from the baseline.

The scripts require the explicit arguments `--authorized-smcinvoke-trial` and `--authorized-smcinvoke-restore`. Backups and recovery must be checked in TWRP before any write.

**Specific authorization is pending.** No partitions were written for this trial. Boot, camera, protected video and secure services may be affected. Registration and loaded identity do not prove secure-world calls. Camera and protected playback need separate checks after boot.

The [preparation](../tools/prepare_smcinvoke_trial_image.py) is local. The [probe](../tools/probe_smcinvoke_device.py) is read-only. The [write](../tools/write_smcinvoke_trial.sh) and [restore](../tools/restore_smcinvoke_trial.sh) scripts target TWRP and require specific authorization for `vendor_dlkm_a` and `vbmeta_a`, verified backups and unmounted partitions.
