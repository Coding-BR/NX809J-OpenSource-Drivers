# Registro de logs e trabalho / Log registration and work

Referência local: `NX809J-apoio-compilacao/recuperacao-e-compilacoes/verified-stock-union-20261230/zte_tpd.ko`, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. Módulo original do aparelho, sem licença de redistribuição estabelecida. O binário não é incluído.

A análise LLVM mostrou leitura do identificador de chip como byte sem sinal. A candidata anterior o imprimia com sinal. A correção elimina oito diferenças de formatação na matriz de 80 casos. [Antes e depois](../../validation/zte-tpd-zlog-register-20270101/).

Em dez casos com memória alocada inicialmente preenchida, o conteúdo bruto difere. A candidata zera toda a alocação. O caminho original observado usa vmalloc e conserva o restante do conteúdo. A diferença é intencional e impede afirmar equivalência integral. A simulação de registro usa alocação bem-sucedida e serviços de log simulados. Outros 72 casos cobrem inicialização, trabalho e cancelamento.

The candidate clears the allocation. Ten modeled cases therefore differ in raw buffer contents. Physical log delivery and the allocator's actual runtime contents remain unverified.

## Ferramentas locais / Local tools

A consulta somente de leitura usou Android Platform Tools 37.0.3-16887417, obtido de https://dl.google.com/android/repository/platform-tools-latest-linux.zip . ZIP local em `NX809J-apoio-compilacao/google-platform-tools-20270101/platform-tools.zip`, SHA-256 `214548146cadb2ca3508143d8a1d4be4c59de5bb837253e3ede89ed74cf450d1`. Distribuição Google sujeita aos termos do Android SDK. O ZIP não é incluído no repositório. O NX809J iniciou com kernel 6.12.23, slot A, e o arquivo original de `zte_tpd` manteve o hash acima. Nenhuma gravação ou carregamento foi feito.
