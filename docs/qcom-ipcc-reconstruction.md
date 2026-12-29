# qcom-ipcc — reconstrução offline / Offline reconstruction

A fonte pública OnePlusOSS fixada no [manifesto](../references/nx809j-boot-candidates/qcom-ipcc.json) reproduziu o módulo original do NX809J. A comparação obteve 14/14 funções idênticas em bytes e 29/29 CRCs de importação gerados dos objetos do kernel. Não há exportações no original.

As seções e relocações normalizadas e os metadados verificados também coincidem. A candidata permanece sem assinatura. Nenhum módulo foi instalado ou carregado. A aceitação pelo kernel e a operação no aparelho seguem sem teste.

## English

The pinned OnePlusOSS source matched 14/14 original function bytes and 29/29 import CRCs generated from kernel objects. The original has no exports. Normalized sections, relocations and checked metadata also matched. The unsigned candidate remains uninstalled. Kernel acceptance and device operation remain untested.

[Reports](../validation)
