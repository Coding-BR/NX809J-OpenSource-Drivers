# Escritores de gestos / Gesture writers

O original local NX809J tem SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. O cabeçalho `drivers/zte_tpd/zte_tpd_zlog.h` declara os tipos usados nos seis campos. Os callbacks de destino do original têm prefixo KCFI `0x6af8b499`. A candidata anterior falhou na chamada indireta simulada. Os escritores de palma, despertar e quadros também passavam valores sem normalização. A correção usa os tipos declarados e converte valores não nulos em 1 nesses três caminhos.

O [teste](../../validation/zte-tpd-gesture-writes.json) compara 216 combinações de entradas, presença do callback e retorno simulado. O parser de entrada e os callbacks são modelados. Não há teste de hardware. A origem é o módulo original local e os cabeçalhos já presentes no projeto. Nenhuma fonte externa nova foi incorporada. A candidata compilada tem SHA-256 `5e62f120fa8df25686509a2d450c2ba325f3372d2a3a3d8e480ef2bc347dda42`.

The local stock module and existing header supplied the evidence. The test models input parsing and callbacks. Hardware behavior remains unverified.
