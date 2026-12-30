# btfmcodec · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](btfmcodec-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com normalização de layout.** Coincidem 59/59 funções, 64/64 CRCs de importação, 3/3 CRCs de exportação e a dependência `rproc_qcom_common`. A assinatura PKCS#7 local Coding-BR foi verificada. Passaram 6 verificações simuladas dos nomes de estado.

A ordem das funções, strings, dados somente leitura e registros de desempilhamento difere. O verificador compara o código e o prefixo CFI por função, as strings, os objetos e relocações de dados e os registros de desempilhamento por função. A comparação bruta de seções permanece divergente. O mapa da tabela anônima está nos arquivos do driver.

A aceitação pelo kernel e o funcionamento físico seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with layout normalization.** All 59/59 functions, 64/64 import CRCs, 3/3 export CRCs and the `rproc_qcom_common` dependency match. The local Coding-BR PKCS#7 signature was verified. Six simulated state-name checks passed.

Function, string, read-only data and unwind record ordering differs. The verifier compares code and CFI prefixes per function, strings, data objects and relocations, and unwind records per function. Raw section comparison remains different. The anonymous table map is included with the driver.

Kernel acceptance and hardware behavior remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-btfmcodec/SOURCE.md) · [Código / Code](../drivers/btfmcodec/) · [Auditoria / Audit](../validation/btfmcodec-candidate.json) · [Layout](../validation/btfmcodec-layout.json) · [Seções / Sections](../validation/btfmcodec-runtime.json) · [Certificado / Certificate](../certificates/coding-br-btfmcodec.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/btfmcodec.ko PROVIDER_DIR=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_btfmcodec.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.


## Comparação adicional de ordem de funções / Additional function-order comparison

A [comparação com referências normalizadas](../validation/btfmcodec-mapped-runtime.json)
passou nas seções verificadas. O mapa de dados anônimos foi conferido com os
bytes dos dois módulos. O [relatório de versões](../validation/btfmcodec-mapped-versions.json)
registra os CRCs do novo candidato. A compilação usou CRCs do original como
entrada de diagnóstico. A validação independente dos provedores permanece pendente.
Nenhum acesso ao aparelho ocorreu nesta rodada.

The [mapped comparison](../validation/btfmcodec-mapped-runtime.json) passed its
checked sections. The anonymous data map was checked against bytes in both
modules. The [version report](../validation/btfmcodec-mapped-versions.json) records
the new candidate CRCs. The build used stock CRCs as diagnostic input.
Independent provider validation remains pending. No device access occurred in
this round.

[Duas compilações idênticas / Two identical builds](../validation/btfmcodec-mapped-reproducibility.json) usaram mapeamento de caminhos de depuração. / Debug paths were mapped for both builds.

## Auditoria adicional de fontes / Additional source audit

A [auditoria](../validation/btfmcodec-source-crc-audit.json) encontrou 64/64
CRCs de importação em objetos de fontes documentadas. A [sonda do kernel](../tools/build_btfm_rmnet_kernel_crcs.sh)
compilou os objetos adicionais de áudio, string e remoteproc. O objeto remoteproc
usa uma opção explícita de configuração. A nova compilação reproduziu o hash
`048cf110aef0b93e9189341a790071e10a26e053a75024ba5355e56277a675fc`.
O resultado é offline. A configuração e o comportamento físico não foram
revalidados nesta rodada.

The [audit](../validation/btfmcodec-source-crc-audit.json) found source-object
CRC matches for all 64 imports. The remoteproc object uses an explicit
configuration flag. The new build reproduced the same candidate hash. Device
configuration and physical behavior were not revalidated in this round.
