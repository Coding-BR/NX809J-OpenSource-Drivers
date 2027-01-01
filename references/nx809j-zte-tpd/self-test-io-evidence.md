# Ciclo de autoteste / Self-test lifecycle

A referência é o módulo original local NX809J, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. A comparação ARM64 exercita leitura e escrita de autoteste com alocação, callback, retorno, posição de arquivo e liberação de memória simulados. Inclui ausência de callback, tipo inválido, falha de alocação e mudança de posição durante a alocação.

Os 1.728 cenários coincidiram com a candidata publicada. O retorno de leitura do original é o comprimento retornado pelo callback, inclusive quando a cópia simulada é parcial. A comparação preserva esse comportamento. Não houve execução física do autoteste. [Resultado](../../validation/zte-tpd-self-test-io-20270101/self-test-io.json).

The modeled self-test lifecycle matched in 1,728 cases. The stock read returns the callback length even for a short modeled user copy. Hardware self-test remains unverified. No external source was added.
