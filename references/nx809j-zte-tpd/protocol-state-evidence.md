# Estados do protocolo / Protocol states

A referência é o módulo original local NX809J, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. A desmontagem LLVM mostra que o callback de recalibração usa o prefixo `0x24203a8e`, igual ao de envio de mensagens. O campo de habilitação de IRQ é consultado pelo bit 0 na entrada em modo normal. Os tipos e campos usados estão em `zte_tpd_tcm_layout.h` e `zte_tpd_syna_layout.h`.

A candidata anterior divergiu em 168 de 1.200 cenários. A correção usa o callback tipado, a duração de espera do dispositivo e o bit de IRQ do original. A comparação também exercita a notificação de reinicialização com fila e estado pendente simulados. [Antes e depois](../../validation/zte-tpd-protocol-state-20270101/). Nenhuma fonte externa nova foi incorporada.

The corrected paths passed 1,200 modeled scenarios covering rezero, normal sensing and unexpected-reset notification. Hardware timing and suspend/resume remain unverified.
