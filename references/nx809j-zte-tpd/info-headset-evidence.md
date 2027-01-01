# Informações e headset / Module information and headset

O original local NX809J tem SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. A desmontagem LLVM mostra o tipo de callback `0x73fc0d79` na leitura de informações e `0x6af8b499` na escrita de headset. A escrita normaliza o valor para 0 ou 1. Os offsets são `0xe20` e `0xe70`, respectivamente.

A candidata anterior divergiu em 12 de 72 cenários de escrita e em 816 de 2.304 cenários de informações. Após corrigir os tipos, restaram 99 diferenças no limite de formatação. O original executa `brk #0x5512` nesse caminho, enquanto a candidata registrava um aviso e retornava. A correção reproduz a interrupção observada no original. Os testes simulam cópias, formatação, callbacks e leitura de usuário. [Resultados](../../validation/zte-tpd-info-headset-20270101/).

The stock module shows the two callback types and the formatting-bound trap. The corrected candidate passed 72 headset and 2,304 module-information scenarios in emulation. Hardware remains untested. No external source was added.
