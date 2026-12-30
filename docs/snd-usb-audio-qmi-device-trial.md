# snd-usb-audio-qmi · Ensaio no aparelho / Device trial

## Português

A candidata está assinada localmente com o certificado público Coding-BR do ensaio. **Instalada e vinculada após boot.** A coleta anterior somente de leitura confirmou o módulo original e os hashes de recuperação. O ensaio autorizado gravou somente as duas partições previstas e verificou os hashes após reiniciar.

Duas compilações limpas com Android Clang r536225, build 12833971, produziram o mesmo ELF. Os 64 CRCs importados e sete etiquetas KCFI de callbacks conferem. O original tem 67 importações. Faltam `_printk`, `ipc_log_string` e `ktime_get`, usados em registro e medição de tempo. O `vermagic` e o runtime normalizado diferem. Os testes simulados cobrem 12.759 cenários auxiliares, 20 de plataforma, 62 de despacho e 19 de descritores USB. A preparação de recursos coincidiu em 23/26 casos. As três diferenças de limpeza são documentadas na revisão.

A pré-verificação das imagens conferiu a assinatura CMS, o hashtree, 319 caminhos com metadados iguais e 23 descritores AVB inalterados. Somente o conteúdo do módulo alvo mudou. As imagens de recuperação correspondem aos hashes lidos no aparelho. Os arquivos grandes e a chave privada permanecem locais em `.build/snd-usb-qmi-prepared/` e `.build/snd-usb-qmi-signed-trial/`. A chave privada não é publicada.

O ensaio requer autorização específica para reiniciar no TWRP, gravar `vendor_dlkm_a` e `vbmeta_a` e reiniciar o Android. Se o boot ou a verificação falhar, a recuperação prevista restaura o par anterior pelo TWRP. Há risco de falha de boot e necessidade de recuperação manual. O teste de identidade e vínculo não comprova áudio USB real, DSP, IOMMU, transporte QMI ou concorrência. A validação de áudio requer um dispositivo USB compatível.

## English

The local candidate is signed with the public Coding-BR trial certificate. **Installed and bound after boot.** Prior read-only collection confirmed the original module and recovery hashes. The authorized trial wrote only the two specified partitions and verified their hashes after reboot.

Two clean builds with Android Clang r536225, build 12833971, produced identical ELF files. All 64 candidate import CRCs and seven callback KCFI tags match. Stock has 67 imports. The missing `_printk`, `ipc_log_string` and `ktime_get` imports concern logging and timing. Local vermagic and normalized runtime differ. Simulated tests cover 12,759 helper cases, 20 platform cases, 62 dispatch cases and 19 USB descriptor cases. Resource preparation matched in 23/26 cases. The review documents three cleanup differences.

Image preflight verified the CMS signature, hashtree, 319 unchanged metadata paths and 23 unchanged AVB descriptors. Only the target module content changed. Recovery images match the device hashes. Large images and the private key remain local in the directories above. The private key is not published.

The trial requires specific authorization to reboot into TWRP, write `vendor_dlkm_a` and `vbmeta_a`, and reboot Android. If boot or verification fails, the planned recovery restores the previous pair through TWRP. Boot failure and manual recovery are possible. Identity and binding do not prove real USB audio, DSP, IOMMU, QMI transport or concurrency. Audio validation requires a compatible USB device.

## Evidências / Evidence

[Revisão / Review](snd-usb-audio-qmi-core-review.md) · [Assinatura / Signature](../validation/snd-usb-audio-qmi-signed-trial.json) · [Pré-verificação / Preflight](../validation/snd-usb-audio-qmi-image-preflight.json) · [Compilação / Build](../tools/build_snd_usb_audio_qmi_core_review.sh) · [Preparação / Preparation](../tools/prepare_snd_usb_audio_qmi_trial_image.py) · [Gravação protegida / Guarded write](../tools/write_snd_usb_audio_qmi_trial.sh) · [Restauração / Recovery](../tools/restore_snd_usb_audio_qmi_trial.sh) · [Verificação somente de leitura / Read-only check](../tools/probe_snd_usb_audio_qmi_device.py)


## Resultado / Result

O Android iniciou com SELinux Enforcing. O módulo ativo corresponde à candidata assinada pelo Build ID e pelo hash do arquivo. O dispositivo `soc:usb_audio_qmi_dev` está vinculado ao driver. Nenhuma restauração foi necessária. [Resultado de leitura](../validation/snd-usb-audio-qmi-device-result.json).

Android booted with SELinux Enforcing. The active module matches the signed candidate by Build ID and file hash. The platform device is bound. No restoration was needed. USB audio data transfer remains unverified.
