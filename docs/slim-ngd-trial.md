# SLIMbus NGD · revisão e ensaio / review and trial

## Português

O controlador `slim_qcom_ngd_ctrl` foi recompilado duas vezes com resultado idêntico. A [cópia assinada](../validation/slim-ngd-signed-trial.json) correspondeu ao original em 44/44 corpos brutos, 118/118 CRCs de importação e 33/33 prefixos KCFI identificáveis. Os metadados examinados e o runtime normalizado coincidiram. Isso não comprova todas as condições de execução.

O [manifesto de fontes](../references/nx809j-slim-qcom-ngd-qmi-source-partial/sources.json) fixa o cabeçalho QMI correspondente ao provedor. A tabela usada veio da [compilação de fontes anterior](slim-qcom-ngd-qmi-source.md). Seus 92 CRCs do kernel e 26 de módulos foram comparados com as versões do original. Os 26 também coincidiram com as exportações dos módulos originais de referência. PDR e Remoteproc continuam parciais na cadeia de fontes. No telefone, os provedores originais estavam ativos.

[Funções](../validation/slim-ngd-current-functions.json) · [KCFI](../validation/slim-ngd-current-kcfi.json) · [Runtime](../validation/slim-ngd-current-runtime.json) · [Versões](../validation/slim-ngd-current-versions.json) · [Metadados](../validation/slim-ngd-current-metadata.json)

As [imagens locais](../validation/slim-ngd-image-preflight.json) passaram na comparação de todos os arquivos extraídos, dos 319 caminhos e dos descritores AVB. O par anterior é o HDCP ativo. O driver de plataforma estava registrado sem controlador vinculado. **A candidata Coding-BR está ativa.** O [ensaio autorizado](../validation/slim-ngd-device-result.json) confirmou boot, identidade e registro. O TWRP e o par de recuperação foram conferidos antes da gravação. Transferências SLIMbus, suspensão e retomada seguem sem teste.

### Reproduzir

O [script](../tools/build_slim_ngd_trial_review.py) recompila o controlador com a tabela de CRCs gerada de fonte, cujo hash está fixado no script. A [compilação original da tabela](slim-qcom-ngd-qmi-source.md) usa `tools/build_source_diagnostic.py` e os manifestos dos provedores. Use Clang Android 19 r536225 e Python com pyelftools. O script exige uma saída nova e confere os CRCs dos provedores contra os módulos originais de referência.

A [preparação](../tools/prepare_slim_ngd_trial_image.py) e a [sondagem](../tools/probe_slim_ngd_device.py) não gravam o aparelho. Os scripts de [gravação](../tools/write_slim_ngd_trial.sh) e [restauração](../tools/restore_slim_ngd_trial.sh) exigem autorização, TWRP confirmado e o par de recuperação verificado.

## English

Two clean controller builds matched. The [signed copy](../validation/slim-ngd-signed-trial.json) matched 44 raw function bodies, 118 import CRCs and 33 identifiable KCFI prefixes. Examined metadata and normalized runtime matched. The QMI header matches the provider layout. The pinned source-generated CRC table contains 92 kernel and 26 module versions. The latter were also checked against stock provider exports. PDR and Remoteproc remain partial in the source chain. Stock providers were live on the phone.

The [local images](../validation/slim-ngd-image-preflight.json) passed extracted-file, metadata and AVB checks. No controller was bound in the observed state. **The Coding-BR candidate is live.** The [authorized trial](../validation/slim-ngd-device-result.json) confirmed boot, identity and registration after TWRP recovery verification. Bus transfers, suspend and resume remain untested.
