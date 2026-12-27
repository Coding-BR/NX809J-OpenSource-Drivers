# Revisão de candidatos pendentes / Pending candidate review

## Português

**rmnet_core.** A fonte OnePlus SM8850 compilou e coincidiu em 435/442 funções. A comparação normalizada falhou. As sete diferenças estão em [resultados](results.json). As fontes LineageOS SM8650 e SM8750 falharam por diferenças de API de estatísticas e de rastreamento, respectivamente.

**lpass_cdc_rx_macro_dlkm.** A fonte NX809J compilou com Bolero 2.85 e SoundWire. Com o compilador Android, 27/64 funções coincidiram byte a byte. Com o Ubuntu Clang 18, 17/64 coincidiram. Esse ensaio ficou pendente. A compilação posterior com Clang 12833971 reproduziu 64/64 funções e passou na comparação offline. Consulte a [auditoria RX](../../docs/lpass-cdc-rx-macro-dlkm-reconstruction.md). Nenhuma versão foi instalada ou carregada.

[Arquivos de origem, revisões e SHA-256](source-files.json) · [Resultados](results.json).

## English

**rmnet_core.** OnePlus SM8850 source built and matched 435/442 functions. Normalized comparison failed. The seven differences are in the [results](results.json). LineageOS SM8650 and SM8750 sources failed on statistics and tracing API differences respectively.

**lpass_cdc_rx_macro_dlkm.** NX809J source built with Bolero 2.85 and SoundWire. Android Clang matched 27/64 functions byte for byte. Ubuntu Clang 18 matched 17/64. That trial remained pending. A later build with Clang 12833971 reproduced 64/64 functions and passed offline comparison. See the [RX audit](../../docs/lpass-cdc-rx-macro-dlkm-reconstruction.md). Nothing was installed or loaded.

[Source files, revisions and SHA-256](source-files.json) · [Results](results.json).

[Pesquisa de infraestrutura de 2026-12-27 / Infrastructure source scan](2026-12-27-infrastructure.md).
