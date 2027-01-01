# Leitura BBAT / BBAT read

O original local NX809J tem SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. A desmontagem LLVM mostra que o callback em `0xfe8` recebe o dispositivo e tem prefixo `0x73fc0d79`. A candidata anterior declarava uma função sem argumentos. A correção usa o tipo de retorno inteiro já declarado no projeto.

A comparação passou em 432 cenários, incluindo callback ausente, tipo inválido, valores retornados, estado alternativo e leituras parciais. A versão anterior divergiu em 96 cenários. [Antes e depois](../../validation/zte-tpd-bbat-20270101/). Nenhuma fonte externa nova foi incorporada.

The stock callback receives the device. All 432 modeled cases passed after correcting its type. Physical BBAT behavior remains unverified.
