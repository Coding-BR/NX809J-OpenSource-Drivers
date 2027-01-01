# Partição de jogo / Game partition

O módulo original local tem SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. O destino `tpd_set_game_partition` tem prefixo KCFI `0x64f25fb2`. A chamada anterior declarava retorno vazio. O campo tipado em `drivers/zte_tpd/zte_tpd_zlog.h` agora fornece o tipo da chamada.

O [teste](../../validation/zte-tpd-game-partition-write.json) compara 12 entradas com cópia de usuário, callback e formatação modelados. O hardware não foi testado. As fontes são o módulo local e o cabeçalho existente. Nenhuma fonte externa nova foi incorporada. SHA-256 da candidata `5f3f6c524de7d33f580d92dfb422b3246b44f4b494c2fe387dd0fd5068553058`.

The local stock module and existing header supplied the evidence. The test models user copies, the callback and formatting. Hardware behavior remains unverified.
