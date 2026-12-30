# SLIMbus NGD com QMI correspondente / SLIMbus NGD with matching QMI

## Português

A [revisão anterior](slim-qcom-ngd-source-partial.md) compilou 31/44 funções brutas. A inclusão do cabeçalho QMI usado pelo provedor corrigiu a disposição de `qmi_txn`. A nova compilação apresentou 44/44 funções brutas coincidentes, runtime normalizado coincidente, 118/118 CRCs de importação e dependências coincidentes. Não há exportações próprias nesse módulo.

A cadeia ainda inclui PDR e Remoteproc parciais devido ao GLINK. O controlador permanece classificado como correspondência offline com provedor parcial. A comparação de objetos não comprova funcionamento físico. Nenhum módulo foi instalado ou carregado nesta rodada.

### Evidências e reprodução

- [Relatório](../validation/slim-qcom-ngd-qmi-source-candidate.json) · [Funções e runtime](../validation/slim-qcom-ngd-qmi-source/).
- [Fontes e correção do cabeçalho](../references/nx809j-slim-qcom-ngd-qmi-source-partial/SOURCE.md) · [Manifesto](../references/nx809j-slim-qcom-ngd-qmi-source-partial/sources.json).
- [Cadeia Remoteproc](qcom-q6v5-source-remoteproc.md) · [PDR](../references/nx809j-pdr-interface-source-partial/SOURCE.md).

O procedimento de [compilação anterior](slim-qcom-ngd-source-partial.md) usa os mesmos pré-requisitos. Para reproduzir esta revisão, substitua `--reference` por `nx809j-slim-qcom-ngd-qmi-source-partial` e escolha uma nova pasta de saída e cache. O resultado permanece sem teste no aparelho.

## English

The [previous review](slim-qcom-ngd-source-partial.md) matched 31/44 raw functions. Including the QMI provider header corrected the `qmi_txn` layout. The new build matches 44/44 raw functions, normalized runtime, all 118 import CRCs and dependencies. The module has no exports.

PDR and Remoteproc remain partial through GLINK. The controller therefore remains an offline match with a partial provider. No module was installed or loaded. The earlier reproduction command applies with the new reference name above and fresh output and cache directories.
