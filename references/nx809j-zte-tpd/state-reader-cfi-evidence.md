# Leitores de caneta, headset e suspensão / Pen, headset and suspend readers

A referência local é o módulo original NX809J, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. A desmontagem LLVM mostra o prefixo de callback `0x73fc0d79` nos três leitores. Os callbacks estão nos offsets `0xf80`, `0xe78` e `0xe58`. O tipo de `tpd_get_palm_mode` corresponde ao prefixo observado.

A versão anterior divergiu em 270 de 1.215 cenários. A correção passou nos 1.215 com formatação, cópia e callbacks simulados. [Antes](../../validation/zte-tpd-state-reads-20270101/state-reads-before.json) · [Depois](../../validation/zte-tpd-state-reads-20270101/state-reads.json). Nenhuma fonte externa nova foi incorporada.

The local stock module uses the same callback type prefix as `tpd_get_palm_mode`. All 1,215 modeled cases passed after correction. Physical behavior remains unverified.
