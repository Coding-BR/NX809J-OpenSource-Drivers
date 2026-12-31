# mem_buf · Revisão offline / Offline review

## Português

A candidata usa `mem-buf.c` e `mem-buf-gh.c` do [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/tree/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/soc/qcom/mem_buf). O [manifesto](../references/nx809j-mem-buf/sources.json) fixa os arquivos, hashes e a origem dos cabeçalhos já presentes no projeto. O [Kbuild](../drivers/mem_buf/Kbuild) registra a configuração utilizada.

As 39 funções comparadas coincidem byte a byte. As seções de execução e relocações comparadas coincidem na análise normalizada, assim como os metadados selecionados. Os 123 CRCs de importação coincidem, com 78 símbolos do kernel e 45 dos provedores `mem_buf_dev` e `mem_buf_msgq` compilados de fonte. Duas compilações independentes coincidiram na comparação normalizada.

**A candidata continua parcial.** Cinco dos seis CRCs de exportação coincidem. `prepare_altmap` tem CRC original `0x84156a8a` e CRC da candidata `0xa68c6fd7`. A classe das seis exportações coincide. A diferença de CRC exige identificar os tipos e cabeçalhos exatos usados pelo fabricante. Não foi forçado nenhum CRC. A equivalência ABI completa permanece pendente.

Os [resultados](../validation/mem-buf-source-review-candidate.json) e as [comparações](../validation/mem-buf-source/) descrevem o escopo. Não houve assinatura, instalação ou teste no aparelho. Os resultados não comprovam funcionamento do hardware nem dos provedores transitivos.

## English

The candidate uses `mem-buf.c` and `mem-buf-gh.c` from [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/tree/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/soc/qcom/mem_buf). The [manifest](../references/nx809j-mem-buf/sources.json) pins files, hashes and the origins of headers already present in the project. [Kbuild](../drivers/mem_buf/Kbuild) records the configuration.

All 39 compared functions match byte for byte. Compared runtime sections and relocations match under normalized analysis, as do selected metadata. All 123 import CRCs match, using 78 kernel symbols and 45 from source-built `mem_buf_dev` and `mem_buf_msgq` providers. Two independent builds matched under normalized comparison.

**The candidate remains partial.** Five of six export CRCs match. The stock `prepare_altmap` CRC is `0x84156a8a` and the candidate CRC is `0xa68c6fd7`. All six export classes match. The CRC difference requires the exact manufacturer types and headers to be identified. No CRC was forced. Complete ABI equivalence remains pending.

The [result](../validation/mem-buf-source-review-candidate.json) and [comparisons](../validation/mem-buf-source/) describe the scope. No signing, installation or device test was performed. Hardware operation and transitive provider behavior remain unverified.

## Reprodução / Reproduction

Use the prepared ARM64 kernel source and output, pinned Clang r536225, Python with pyelftools, the original module and a completed source build of `mem_buf_msgq` with its `mem_buf_dev` provider. The provider build and receipt must match the pinned reports. Use a new output path without spaces or parentheses.

~~~sh
python3 tools/build_mem_buf_review.py \\
  --kernel "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \\
  --stock "$STOCK_DIR/mem_buf.ko" \\
  --provider-build "$PROVIDER_BUILD" --provider-report "$PROVIDER_REPORT" \\
  --output "$NEW_DIR"
~~~
