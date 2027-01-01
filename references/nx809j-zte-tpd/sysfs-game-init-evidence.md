# Sysfs, modo de jogo e identificação / Sysfs, game mode and identification

Referência local: módulo original `NX809J-apoio-compilacao/recuperacao-e-compilacoes/verified-stock-union-20261230/zte_tpd.ko`, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. A candidata corresponde ao SHA-256 `4d7a1c7b1165fa38471aa95266ef6b6381836a3427d238f5b83462d084577051`. O binário original não tem licença de redistribuição estabelecida e não é incluído.

Seis callbacks sysfs passaram em 549 casos ARM64 com formatação e leitura simuladas. Os logs são ignorados. Outros 433 casos cobrem a seleção do modo de jogo e a identificação do painel, incluindo 72 chamadas simuladas ao comando de jogo. [Resultados](../../validation/zte-tpd-sysfs-game-init-20270101/). Nenhuma fonte externa nova foi incorporada.

Six sysfs callbacks, game-mode dispatch and touch identification matched in modeled execution. Logs and physical hardware remain unverified.
