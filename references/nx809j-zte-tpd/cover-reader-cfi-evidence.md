# Leitores de capa, luva e dobra / Cover, glove and fold readers

O original local tem SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. A desmontagem LLVM dos três leitores mostra verificação do prefixo `0x73fc0d79` antes da chamada. O mesmo prefixo é usado por `tpd_get_palm_mode`. Os campos de callback estão em `0xe38`, `0xe48` e `0xfb8`.

A candidata anterior divergiu em 144 de 648 cenários. Os leitores agora usam o tipo declarado de retorno inteiro. O teste executa código ARM64 com callbacks, formatação e cópias simulados, incluindo leituras parciais, posições não nulas e tipos inválidos. [Antes](../../validation/zte-tpd-cover-reads-20270101/cover-reads-before.json) · [Depois](../../validation/zte-tpd-cover-reads-20270101/cover-reads.json). Nenhuma fonte externa nova foi incorporada.

The local stock module shows the same callback type prefix as `tpd_get_palm_mode`. All 648 modeled cases passed after the type correction. Physical behavior remains unverified.
