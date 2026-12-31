# Áudio `machine_dlkm` no NX809J · revisão offline

## Português

A candidata em [código-fonte](../variants/nx809j-machine-dlkm-port/) foi compilada para ARM64 em duas pastas independentes. Os arquivos resultantes são idênticos entre si. A compilação usa CRCs de provedores originais fornecidos para diagnóstico. Os 103 CRCs coincidem com os do módulo original. Ainda precisamos obter e verificar os CRCs a partir das fontes dos provedores.

Os 42 corpos de função comparados têm bytes iguais antes de aplicar as realocações. A comparação normalizada do módulo completo ainda diverge. Há diferenças em dados somente leitura e referências de código e tabelas. A igualdade dos corpos e CRCs não comprova equivalência integral.

A fonte pública da plataforma SM8850 forneceu a base. O `Kbuild` dessa revisão não seleciona `audio_machine.o`, então a montagem usada aqui é uma configuração experimental. Foram ajustados os limites de detecção do headset, as teclas e os componentes AW882xx da interface MI2S principal conforme os dados do original. Também foi restaurado o registro do estado USB-C. Os detalhes e hashes estão no [manifesto das fontes](../variants/nx809j-machine-dlkm-port/sources.json).

Os testes ARM64 compararam 2.930 nomes de interface, 144 casos de três funções de dados e recuperação do cartão e 48 casos de troca USB-C. Os serviços e campos de dispositivo foram simulados. Os testes não cobrem todos os caminhos do driver, o codec físico ou a reprodução de áudio.

**Estado parcial.** Nenhum módulo foi instalado ou testado no aparelho. A candidata não deve ser carregada. Faltam revisar as realocações e tabelas, validar os provedores por fonte e ampliar os testes de inicialização, roteamento e suspensão.

## English

The [source candidate](../variants/nx809j-machine-dlkm-port/) builds for ARM64. Two independent output directories produced identical files. All 103 import CRCs match stock because the diagnostic build uses stock providers. Source-built provider CRCs still need verification.

All 42 compared function bodies match before relocations are applied. The normalized full-module comparison still differs in read-only data and code/table references. This does not establish complete equivalence.

The public SM8850 source supplied the starting point. Its `Kbuild` does not select `audio_machine.o`, so this build uses an experimental configuration. Headset thresholds, key codes, primary MI2S AW882xx components and USB-C logging were aligned with the observed stock data. The [source manifest](../variants/nx809j-machine-dlkm-port/sources.json) records provenance and changes.

ARM64 simulation covered 2,930 interface names, 144 card helper cases and 48 USB-C swap cases. Device fields and services were simulated. No device installation or physical audio test was performed. The candidate remains partial and must not be loaded.

## Evidências e reprodução

- [Resumo](../validation/machine-dlkm-20261231-candidate.json) e [comparações e testes](../validation/machine-dlkm-20261231-helpers/).
- [Compilação de diagnóstico](../tools/build_machine_dlkm_diagnostic.sh) usa `KERNEL_SOURCE`, `KERNEL_OUT`, `STOCK_MODULE`, `STOCK_SYMVERS` e `OUT`. Requer Clang ARM64 e uma árvore de kernel preparada.
- [Fonte SM8850 fixada](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/audio-kernel/asoc) e [documentação de ASoC do Linux](https://docs.kernel.org/sound/soc/index.html).
