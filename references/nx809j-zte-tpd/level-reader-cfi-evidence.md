# Tipos dos leitores de nível / Level-reader types

O módulo original do NX809J, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`, foi comparado com a candidata local anterior `739e0e4fee6e3b07d86875e574ecb92ce4719abdb87c58c3168d61111f998e96`. Nos cinco leitores, a candidata anterior compilava o callback como função de retorno vazio. A verificação de tipo esperava `0xb990318e`, enquanto os callbacks do original e da candidata tinham prefixo `0x73fc0d79`. A chamada simulada parava na verificação.

Os leitores agora usam o tipo dos ponteiros declarados em `zte_tpd_zlog.h`, derivado das funções `tpd_get_*`. O teste confere os prefixos das cinco funções e compara chamadas, leitura parcial e posição do arquivo. [Resultado](../../validation/zte-tpd-level-reads.json). A alteração usa o original local e os cabeçalhos existentes. Nenhuma nova fonte externa foi incorporada.

The stock module was compared with the previous local candidate. The previous readers compiled a void-returning callback type, whose expected tag differed from the actual callback tag. The corrected readers use the declared callback pointer types. The test checks the five target prefixes and compares modeled calls, short reads and offsets. No external source was added.
