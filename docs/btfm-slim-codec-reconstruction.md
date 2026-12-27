# btfm-slim-codec · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Candidato offline.** Codec Bluetooth e FM via SLIMbus. 38/38 entradas de versão e 35/35 funções com bytes idênticos. Os dados e relocações coincidem após mapear dois nomes gerados pelo compilador. Foram testadas 256 entradas da classificação de portas FM. O cabeçalho público acrescenta uma declaração cuja ABI no kernel ainda precisa de confirmação.

A declaração `slim_stream_unprepare_disconnect_port` veio do cabeçalho público. A implementação original do kernel e sua ABI exigem revisão antes de qualquer ensaio.

[Fontes](../references/coding-br-btfm-slim-codec/SOURCE.md) · [Código](../drivers/btfm_slim_codec/) · [Auditoria](../validation/btfm-slim-codec-candidate.json) · [Funções](../validation/btfm-slim-codec-function-comparison.json) · [Seções](../validation/btfm-slim-codec-runtime-comparison.json) · [Teste local](../validation/btfm-slim-codec-host-test.txt).

Versão `coding-br-btfm-slim-codec-1` · Build ID `f347eae80b2d03a715e0db402d4fd7874731502a` · SHA-256 assinado `668f90b88afe910bf888037789e8127cec67862ab85c79519a5f663519f652da`.

A assinatura PKCS#7 foi verificada com o [certificado público](../certificates/coding-br-btfm-slim-codec.pem). Os CRCs de importação vieram da tabela diagnóstica dos módulos originais. O prefixo de release de vermagic difere, enquanto os demais campos coincidem. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. Nenhum módulo foi instalado nesta rodada.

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

The public header supplies the `slim_stream_unprepare_disconnect_port` declaration. The original kernel implementation and ABI need review before any trial.

[Sources](../references/coding-br-btfm-slim-codec/SOURCE.md) · [Code](../drivers/btfm_slim_codec/) · [Audit](../validation/btfm-slim-codec-candidate.json) · [Functions](../validation/btfm-slim-codec-function-comparison.json) · [Sections](../validation/btfm-slim-codec-runtime-comparison.json) · [Host test](../validation/btfm-slim-codec-host-test.txt).

The public Coding-BR certificate verified the local PKCS#7 signature. Import CRCs came from the diagnostic table of original modules. The release prefix in vermagic differs while the remaining fields match. Kernel acceptance and physical behavior remain untested. No module was installed in this round. The command above builds locally using the matching toolchain and diagnostic symbol table.
