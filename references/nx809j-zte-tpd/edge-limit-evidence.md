# Limites de borda / Edge limits

Referência local: `NX809J-apoio-compilacao/recuperacao-e-compilacoes/verified-stock-union-20261230/zte_tpd.ko`, módulo original do NX809J. SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`. Artefato do dispositivo, sem licença de redistribuição estabelecida. O binário não é publicado aqui. A candidata anterior foi identificada pelo commit `f08157d0cf8b90ce489322628cb46083bd727818` e SHA-256 `b877e4422e81633224759829c666c294f47a28bf989dffbdd7f8910386cd80e3`.

A comparação ARM64 da leitura encontrou 70 diferenças em 280 cenários. A ordem das cópias do texto de ajuda deixava um terminador NUL no início de `jitter_timer`. A mudança na ordem preserva o texto observado no original. Os 280 cenários passaram após a correção. A escrita coincidiu em 288 cenários com busca de palavras, conversão numérica e cópia de usuário simuladas. Os testes não verificam o controlador físico. [Resultados](../../validation/zte-tpd-edge-limit-20270101/).

The modeled read comparison exposed a NUL at the start of `jitter_timer`. Reordering the help-text copies restored the observed stock output. Read and write comparisons passed with modeled kernel services. No new external source was used.
