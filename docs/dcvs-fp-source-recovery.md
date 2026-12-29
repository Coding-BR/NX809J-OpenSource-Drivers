# DCVS fast path

## Português

O [dcvs_fp](../references/nx809j-boot-candidates/dcvs_fp.json) passou na comparação offline de 6/6 funções, 14/14 CRCs de importação, 1/1 CRC de exportação e layout selecionado. A compilação usa as fontes públicas do OnePlus SM8850 e provedores compilados de `qcom_rpmh` e `cmd-db`.

Foram ajustados dois caminhos de inclusão para selecionar os cabeçalhos RPMh e command-db correspondentes à fonte usada na reconstrução. O manifesto registra as substituições e os hashes. O [relatório](../validation/boot-dcvs_fp-candidate.json) e a [comparação de layout](../validation/boot-dcvs_fp-layout.json) estão disponíveis.

Nenhum módulo foi assinado, instalado ou carregado. O comportamento no aparelho permanece sem teste.

## English

The [dcvs_fp](../references/nx809j-boot-candidates/dcvs_fp.json) candidate matched 6/6 function byte sequences, 14/14 import CRCs, 1/1 export CRC and selected layout checks offline. The build uses public OnePlus SM8850 sources and source-built `qcom_rpmh` and `cmd-db` providers.

Two include paths select the matching RPMh and command-db headers. The manifest records the replacements and hashes. See the [report](../validation/boot-dcvs_fp-candidate.json) and [layout comparison](../validation/boot-dcvs_fp-layout.json).

No module was signed, installed or loaded. Device behavior remains untested.
