# btfm-slim-codec · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](btfm-slim-codec-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** Codec Bluetooth e FM via SLIMbus. 38/38 entradas de versão e 35/35 funções com bytes idênticos. Os dados e relocações coincidem após mapear dois nomes gerados pelo compilador. Foram testadas 256 entradas da classificação de portas FM. O cabeçalho público acrescenta uma declaração cuja ABI foi conferida com o provedor original.

A implementação OnePlus e os tipos privados permitiram reproduzir os CRCs de três exportações SLIM, incluindo `slim_stream_unprepare_disconnect_port`, do módulo original. Os provedores `slimbus`, `btpower` e `btfmcodec` foram conferidos diretamente. [Sondagem](../validation/btfm-slim-abi-probe.json) · [Fontes](../references/nx809j-slim-abi/SOURCE.md).

[Fontes](../references/coding-br-btfm-slim-codec/SOURCE.md) · [Código](../drivers/btfm_slim_codec/) · [Auditoria](../validation/btfm-slim-codec-candidate.json) · [Funções](../validation/btfm-slim-codec-function-comparison.json) · [Seções](../validation/btfm-slim-codec-runtime-comparison.json) · [Teste local](../validation/btfm-slim-codec-host-test.txt).

Versão `coding-br-btfm-slim-codec-1` · Build ID `f1cf9b9c7645d70ff9b9564161ab7e9b51598aa1` · SHA-256 assinado `0270fde1cc3a7d0a56da4574439c1cb0cadad0931a30cc051dc5fa9580fe37a4`.

A assinatura PKCS#7 foi verificada com o [certificado público](../certificates/coding-br-btfm-slim-abi.pem). Os CRCs de importação vieram da tabela diagnóstica dos módulos originais. O prefixo de release de vermagic difere, enquanto os demais campos coincidem. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. Nenhum módulo foi instalado nesta rodada.

Para reproduzir, prepare a [toolchain](../references/android-clang-r536225/SOURCE.md), o kernel e a tabela diagnóstica. Execute com diretório de saída novo

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/btfm_slim_codec.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_btfm_slim_codec.sh
~~~

O Python de teste requer pyelftools. A assinatura exige uma chave privada local e o `scripts/sign-file` do kernel. As chaves privadas não são publicadas.

## English

**Offline candidate.** Bluetooth and FM SLIMbus codec. 38/38 version entries and 35/35 function byte sequences match. Data and relocations match after mapping two compiler-generated names. All 256 byte inputs to FM port classification were tested. The public header adds a declaration whose kernel ABI still needs confirmation.

The OnePlus implementation and private types reproduced three stock SLIM export CRCs, including `slim_stream_unprepare_disconnect_port`. The `slimbus`, `btpower` and `btfmcodec` providers were checked directly. [Probe](../validation/btfm-slim-abi-probe.json) · [Sources](../references/nx809j-slim-abi/SOURCE.md).

[Sources](../references/coding-br-btfm-slim-codec/SOURCE.md) · [Code](../drivers/btfm_slim_codec/) · [Audit](../validation/btfm-slim-codec-candidate.json) · [Functions](../validation/btfm-slim-codec-function-comparison.json) · [Sections](../validation/btfm-slim-codec-runtime-comparison.json) · [Host test](../validation/btfm-slim-codec-host-test.txt).

The public Coding-BR certificate verified the local PKCS#7 signature. Import CRCs came from the diagnostic table of original modules. The release prefix in vermagic differs while the remaining fields match. Kernel acceptance and physical behavior remain untested. No module was installed in this round. The command above builds locally using the matching toolchain and diagnostic symbol table.

Para reproduzir a sondagem, use `tools/build_btfm_slim_abi_probe.sh` com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK_PROVIDER` apontando para `slimbus.ko` e `OUT` novo. Nunca carregue a sondagem. / Reproduce the probe with those variables. Never load the probe.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-btfm-slim-codec-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
