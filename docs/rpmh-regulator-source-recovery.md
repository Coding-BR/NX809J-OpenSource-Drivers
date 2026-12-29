# RPMh regulator

## Português

O [rpmh-regulator](../references/nx809j-boot-candidates/rpmh-regulator.json) passou na comparação offline de 19/19 funções, 38/38 CRCs de importação e layout selecionado. Não há exportações neste módulo. O build utiliza as fontes públicas do OnePlus SM8850 e os provedores compilados `qcom_ipc_logging`, `cmd-db`, `proxy-consumer`, `debug-regulator` e `qcom_rpmh`.

A configuração habilita os controles de depuração e de consumo proxy do regulador. Dois caminhos de inclusão selecionam os cabeçalhos RPMh e command-db correspondentes. O manifesto registra as fontes, revisões e hashes. Consulte o [relatório](../validation/boot-rpmh-regulator-candidate.json) e a [comparação de layout](../validation/boot-rpmh-regulator-layout.json).

Nenhum módulo foi assinado, instalado ou carregado. A resposta elétrica dos reguladores permanece sem teste.

## English

The [rpmh-regulator](../references/nx809j-boot-candidates/rpmh-regulator.json) candidate matched 19/19 function byte sequences, 38/38 import CRCs and selected layout checks offline. It has no exports. The build uses public OnePlus SM8850 sources and source-built providers for the five dependencies listed above.

The configuration enables regulator debug and proxy-consumer controls. Two include paths select the matching RPMh and command-db headers. The manifest records source revisions and hashes. See the [report](../validation/boot-rpmh-regulator-candidate.json) and [layout comparison](../validation/boot-rpmh-regulator-layout.json).

No module was signed, installed or loaded. Electrical regulator behavior remains untested.
