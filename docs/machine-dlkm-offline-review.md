# Áudio machine_dlkm no NX809J · revisão offline

## Português

A [candidata](../variants/nx809j-machine-dlkm-port/) foi compilada duas vezes para ARM64 com arquivos resultantes idênticos. Os 103 CRCs de importação coincidem com o original. Desses, 71 foram gerados de fontes do kernel e 32 de exportações de 12 módulos de áudio compilados de fonte.

Os módulos provedores ainda usam CRCs originais para suas próprias importações. A compilação de diagnóstico de socinfo registrou três símbolos não resolvidos, soc_device_register, add_device_randomness e soc_device_unregister. A cadeia completa dos provedores permanece pendente.

Os 42 corpos de função comparados têm bytes iguais antes das realocações. A comparação do runtime coincide após mapear cinco faixas de dados anônimos verificadas byte a byte, dois caminhos de compilação e a ordem dos oito registros de salto. Oito números de linha das etiquetas de alocação diferem e estão registrados no relatório. Os testes ARM64 cobriram 2.930 nomes de interface, 144 casos de dados e recuperação do cartão e 48 casos de troca USB-C, com serviços e campos simulados. A equivalência funcional integral permanece sem comprovação.

A base pública SM8850 foi fixada no [manifesto](../variants/nx809j-machine-dlkm-port/sources.json). O Kbuild dessa revisão não seleciona audio_machine.o. A montagem é experimental. Limiares do headset, teclas, componentes AW882xx da MI2S principal e registro USB-C foram ajustados conforme o original.

**Estado parcial.** Nenhum módulo foi instalado ou testado no aparelho. A candidata não deve ser carregada. Faltam validar as dependências transitivas e ampliar os testes de inicialização, roteamento e suspensão. A normalização preserva as diferenças de caminhos e linhas no relatório.

## English

The [candidate](../variants/nx809j-machine-dlkm-port/) was built twice for ARM64 with identical output. All 103 import CRCs match stock. Of these, 71 came from kernel source builds and 32 from exports of 12 source-built audio modules.

Provider builds still use stock CRCs for their own imports. The diagnostic socinfo build reported three unresolved symbols, soc_device_register, add_device_randomness and soc_device_unregister. The complete provider chain remains pending.

All 42 compared function bodies match before relocation. Runtime comparison matches after mapping five byte-verified anonymous data ranges, two build paths and the order of eight jump records. Eight allocation-tag line numbers differ and are recorded in the report. ARM64 simulation covered 2,930 interface names, 144 card helper cases and 48 USB-C swap cases using simulated services and fields. Full equivalence remains unproven.

The [manifest](../variants/nx809j-machine-dlkm-port/sources.json) pins the public SM8850 base. Its Kbuild does not select audio_machine.o. The build is experimental. Headset thresholds, keys, primary MI2S AW882xx components and USB-C logging were aligned with stock.

**Partial status.** No module was installed or tested on the device. The candidate must not be loaded. Transitive dependency validation and broader initialization, routing and suspend tests remain pending.

## Evidências e reprodução

- [Resumo](../validation/machine-dlkm-20261231-candidate.json), [relatório de fontes](../validation/machine-dlkm-20261231-helpers/source-abi.json) e [comparações](../validation/machine-dlkm-20261231-helpers/).
- [Comparador normalizado](../tools/compare_machine_runtime.py) e [relatório de runtime](../validation/machine-dlkm-20261231-helpers/runtime.json). A comparação bruta permanece no [relatório anterior](../validation/machine-dlkm-20261231-helpers/runtime-raw.json). / The normalized comparison records the build paths and line differences.
- [Planos fixados](../references/nx809j-machine-dlkm-source-abi/) e [pipeline offline](../tools/build_machine_source_abi.py). Os planos verificam hashes das fontes locais, da configuração e das entradas originais. A origem dos provedores está registrada nos respectivos arquivos SOURCE.md em references/.
- Requer árvore de kernel e saída de compilação preparadas, Clang ARM64, modprobe e os módulos originais. Use uma pasta de saída nova, sem espaços ou parênteses.

~~~sh
python3 tools/build_machine_source_abi.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --stock-symvers "$STOCK_SYMVERS" \
  --output "$NEW_OUTPUT"
~~~

~~~sh
python3 tools/compare_machine_runtime.py \
  --stock "$STOCK_DIR/machine_dlkm.ko" \
  --candidate "$NEW_OUTPUT/machine-a/machine_dlkm.ko" --require-match
~~~

- [Fonte SM8850 fixada](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/audio-kernel/asoc) e [documentação ASoC do Linux](https://docs.kernel.org/sound/soc/index.html).
