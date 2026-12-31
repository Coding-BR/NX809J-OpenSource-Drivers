# HDCP QSEECom · ensaio no NX809J / device trial

## Português

O [ensaio autorizado](../validation/hdcp-device-result.json) instalou a cópia assinada Coding-BR de `hdcp_qseecom_dlkm`. O Android iniciou com SELinux enforcing. O hash do arquivo, o Build ID em execução e o vínculo com `msm_drm` coincidiram com a candidata. O usuário confirmou a imagem normal na tela do telefone.

**A reprodução de vídeo protegido e a comunicação com o firmware seguro ainda não foram testadas.** A tela comum não comprova autenticação HDCP. Suspensão e retomada também permanecem pendentes.

A [revisão offline](hdcp-source-review.md) foi repetida em duas compilações idênticas. A [cópia assinada](../validation/hdcp-signed-trial.json) passou em 78 corpos brutos, 22 CRCs de importação, 16 de exportação e 16 prefixos KCFI de funções exportadas. A comparação normalizada de seções e relocações passou. Não se afirma equivalência integral de comportamento. O Kbuild omitiu BTF sem vmlinux. A verificação usou o proxy QSEE e SCM recompilados e o SMInvoke original, cujo resultado de fonte já foi comparado na [revisão anterior](qseecom-hdcp-rebuild.md).

[Funções](../validation/hdcp-current-functions.json) · [Runtime](../validation/hdcp-current-runtime.json) · [KCFI](../validation/hdcp-current-kcfi.json) · [Versões](../validation/hdcp-current-versions.json) · [Metadados](../validation/hdcp-current-metadata.json) · [Provedores](../validation/hdcp-current-provider-evidence.json)

O [preparo local](../validation/hdcp-image-preflight.json) partiu do par I³C ativo. Os arquivos extraídos e metadados foram conferidos, assim como a assinatura AVB, a árvore de hashes e os 23 descritores restantes. O par anterior foi copiado e conferido no TWRP por USB antes de gravar somente `vendor_dlkm_a` e `vbmeta_a`. A cópia no `/tmp` do TWRP é temporária. A recuperação externa foi preservada no computador.

A primeira tentativa parou antes da escrita por uma divergência nos hashes de pré-condição do script. Os valores foram corrigidos e conferidos antes da gravação bem-sucedida. Os scripts de [gravação](../tools/write_hdcp_trial.sh) e [restauração](../tools/restore_hdcp_trial.sh) verificam os hashes e não reiniciam o aparelho. A [sondagem](../tools/probe_hdcp_device.py) é somente de leitura. A chave privada não é publicada.

## English

The [authorized trial](../validation/hdcp-device-result.json) installed the Coding-BR signed copy of `hdcp_qseecom_dlkm`. Android booted with SELinux enforcing. The file hash, live Build ID and `msm_drm` consumer matched. The user confirmed the ordinary phone screen displayed normally.

**Protected playback and secure firmware interactions remain untested.** An ordinary screen does not prove HDCP authentication. Suspend and resume remain untested.

Two clean builds matched. The [signed copy](../validation/hdcp-signed-trial.json) matched 78 raw function bodies, 22 import CRCs, 16 export CRCs and 16 exported-function KCFI prefixes. Normalized sections and relocations passed. Full behavioral equivalence is not claimed. BTF was skipped without vmlinux. CRC verification used rebuilt QSEE proxy and SCM plus stock SMInvoke, whose source comparison was recorded previously.

The [local image preflight](../validation/hdcp-image-preflight.json) used the active I³C pair. Extracted files, metadata, AVB signature, hashtree and the other 23 descriptors were checked. The previous pair was verified in TWRP over USB before writing only `vendor_dlkm_a` and `vbmeta_a`. TWRP temporary storage is volatile. The host recovery pair was preserved. The first attempt stopped before writing because of incorrect precondition hashes in the script. These were corrected before the successful write.
