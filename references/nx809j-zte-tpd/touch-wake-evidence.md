# Notificação de toque / Touch notification

A comparação ARM64 do ELF original mostrou `__wake_up` com modo 1, uma tarefa exclusiva e chave nula. A macro de compatibilidade descartava o modo e usava `wake_up`, que passa `TASK_NORMAL` (3). A macro agora encaminha os quatro argumentos. As definições constam nos cabeçalhos Linux registrados na [pesquisa](ioctl-research-20270101.json).

The stock ARM64 ELF calls `__wake_up` with mode 1, one exclusive task and a null key. The compatibility macro discarded the mode and used `wake_up`, which passes `TASK_NORMAL` (3). It now forwards all four arguments.

[Comparação de eventos / Event comparison](../../validation/zte-tpd-touch-events.json) · [Referência do ELF / Stock reference](device.json)
