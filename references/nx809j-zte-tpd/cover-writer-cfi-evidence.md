# Escritores de capa, luva e dobra / Cover, glove and fold writers

A referência é o `zte_tpd.ko` original coletado do NX809J, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`, Build ID `f8e6483a2e460be24278b63879be79b55d308d9d`. A análise local com LLVM mostra nos três escritores a normalização por `cset`, a leitura do prefixo do callback e a verificação do tipo `0x6af8b499`. Os campos estão nos offsets `0xe40`, `0xe50` e `0xfc0`. O tipo declarado de `tpd_set_palm_mode` corresponde ao prefixo observado.

A versão anterior divergia em 24 de 84 cenários. A correção usa os tipos declarados e converte entradas não nulas em 1. O teste executa as rotinas ARM64 com parsing e callbacks simulados. [Antes](../../validation/zte-tpd-cover-writes-20270101/cover-writes-before.json) · [Depois](../../validation/zte-tpd-cover-writes-20270101/cover-writes.json). Nenhum arquivo binário do fabricante foi publicado. Nenhuma fonte externa nova foi incorporada.

The local stock module shows boolean normalization and the same callback type prefix in all three writers. The corrected candidate passes all 84 modeled scenarios. Hardware behavior remains unverified.
