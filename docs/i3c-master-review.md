# I³C GENI · revisão e ensaio preparado / review and prepared trial

## Português

O candidato `i3c-master-msm-geni` foi compilado duas vezes com resultado idêntico. A comparação com o original encontrou 74/74 corpos de função, 134/134 CRCs de importação, 42/42 prefixos KCFI e correspondência das seções e relocações examinadas. O módulo não exporta símbolos. Os metadados de carregamento examinados coincidem.

Os 134 CRCs abrangem 123 símbolos do kernel e 11 dos provedores `msm_gpi`, `pinctrl_msm` e `qcom_ipc_logging`. Os três estavam carregados na coleta somente de leitura. A origem e revisão dos arquivos estão no [manifesto](../references/nx809j-i3c-master-msm-geni-strict/sources.json).

A cópia assinada Coding-BR e as imagens locais foram verificadas. **O candidato ainda não foi instalado.** O módulo original estava carregado e o driver de plataforma registrado, com zero controladores vinculados. Mesmo um boot bem-sucedido não comprovará transferências I³C, suspensão ou retomada. O teste pode afetar a comunicação com periféricos e impedir o boot.

[Comparação de origem](../validation/i3c-master-msm-geni-strict-upgrade-candidate.json) · [Assinatura](../validation/i3c-master-signed-review.json) · [Runtime](../validation/i3c-master-signed-runtime.json) · [KCFI](../validation/i3c-master-signed-kcfi.json) · [Imagens](../validation/i3c-master-image-preflight.json)

### Ensaio

A gravação exige autorização específica para `vendor_dlkm_a` e `vbmeta_a`, acesso confirmado ao TWRP e verificação do par de recuperação. Os scripts [de gravação](../tools/write_i3c_master_trial.sh) e [de restauração](../tools/restore_i3c_master_trial.sh) conferem hashes, tamanhos e partições. Nenhum deles reinicia o aparelho. A [sondagem](../tools/probe_i3c_master_device.py) é somente de leitura.

O [script de compilação](../tools/build_i3c_master_review.sh) usa a árvore do kernel correspondente, provedores gerados da fonte e o Clang Android. As imagens exigem a chave AVB local do ensaio, que não é publicada. O [preparador](../tools/prepare_i3c_master_trial_image.py) verifica o par anterior e preserva os demais arquivos.

## English

Two independent builds matched byte for byte. All 74 function bodies, 134 import CRCs, and 42 identifiable KCFI prefixes matched, along with the examined sections, relocations and loading metadata. The 11 module-provider imports come from three providers observed live. The [source manifest](../references/nx809j-i3c-master-msm-geni-strict/sources.json) records provenance.

The signed copy and local images passed the offline checks. **The candidate has not been installed.** No I3C controller was bound in the live baseline. Physical transfers, suspend and resume remain unverified. A trial requires specific authorization, verified TWRP recovery and a backup of the previous pair. The trial may affect peripheral communication or boot.
