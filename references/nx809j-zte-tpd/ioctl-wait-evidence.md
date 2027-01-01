# Esperas e limpeza / Wait and clear

A análise local do módulo original NX809J, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`, Build ID `f8e6483a2e460be24278b63879be79b55d308d9d`, identificou a fila de espera em 0x508 e a lista de relatórios em 0x4f8. A implementação usa os tipos do kernel e a rotina de limpeza compartilhada. O binário não é redistribuído. Nenhuma fonte externa nova foi incorporada.

Local stock analysis identified the wait queue at 0x508 and report list at 0x4f8. The implementation uses kernel types and the shared cleanup routine. The binary is not redistributed. No new external source was incorporated. [Wait comparisons](../../validation/zte-tpd-ioctl-wait.json) · [Clear comparisons](../../validation/zte-tpd-cdev-clear.json)
