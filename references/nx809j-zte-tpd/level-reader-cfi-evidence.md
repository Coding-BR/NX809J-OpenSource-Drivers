# Tipos dos leitores de nível / Level-reader types

O módulo original do NX809J, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`, foi comparado com a candidata local anterior `739e0e4fee6e3b07d86875e574ecb92ce4719abdb87c58c3168d61111f998e96`. Nos cinco leitores, a candidata anterior compilava o callback como função de retorno vazio. A verificação de tipo esperava `0xb990318e`, enquanto os callbacks do original e da candidata tinham prefixo `0x73fc0d79`. A chamada simulada parava na verificação.

Os leitores agora usam o tipo dos ponteiros declarados em `zte_tpd_zlog.h`, derivado das funções `tpd_get_*`. O teste confere os prefixos das cinco funções e compara chamadas, leitura parcial e posição do arquivo. [Resultado](../../validation/zte-tpd-level-reads.json). A alteração usa o original local e os cabeçalhos existentes. Nenhuma nova fonte externa foi incorporada.

The stock module was compared with the previous local candidate. The previous readers compiled a void-returning callback type, whose expected tag differed from the actual callback tag. The corrected readers use the declared callback pointer types. The test checks the five target prefixes and compares modeled calls, short reads and offsets. No external source was added.


## Escritas de configuração / Setting writes

O mesmo problema de tipos foi corrigido em oito escritores de configuração. Para sono, tela apagada e tecla única, a comparação mostrou que o original converte valores não nulos em 1. A candidata agora faz essa conversão. [Teste](../../validation/zte-tpd-setting-writes.json). A comparação usa o módulo original local, os cabeçalhos existentes e callbacks simulados.

The callback types were corrected in eight setting writers. Stock converts nonzero input to 1 for sleep, screen-off and one-key settings. The candidate now matches that conversion. The test uses the local stock module, existing headers and modeled callbacks.

O escritor de rotação de tela também foi ajustado ao tipo declarado. [Teste](../../validation/zte-tpd-display-setting.json). / The display rotation writer now uses the declared type.

A revisão foi ampliada a dez leitores de gestos e estados. Todos usam os tipos declarados e passaram na comparação ampliada de 2.160 cenários. / Ten additional gesture and state readers now use declared types.
