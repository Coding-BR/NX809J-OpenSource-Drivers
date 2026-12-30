# mem_object · revisão offline / offline review

## Português

A [fonte C OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/firmware/qcom/si_core/xts/mem-object.c) e os [cabeçalhos Sony](https://github.com/sonyxperiadev/kernel/tree/8126017fb48771d916ea009a9411d9893f2d0a7e/include/linux/firmware/qcom) estão fixados no [manifesto](../references/nx809j-mem-object/sources.json). Foram acrescentados dois includes de SCM e substituído o uso de DMA_BIT_MASK(64) por ~0ULL para evitar aviso de deslocamento no compilador.

O [módulo ligado](../validation/mem-object-linked-review.json) coincidiu em 15/15 funções brutas, 32/32 CRCs de importação e 4/4 de exportação. Nome, licença, dependências, vermagic e alias coincidiram. Os [quatro prefixos KCFI](../validation/mem-object-kcfi.json) também coincidiram. A [evidência dos provedores](../validation/mem-object-provider-evidence.json) usa 24 versões do kernel, incluindo module_layout, quatro exportações dos objetos `si_core` e `si_core_async`, duas de `qcom-scm` e duas de `mem_buf_dev`. A [nova ligação com o módulo completo si_core_module](si-core-source-review.md) também gerou o mesmo arquivo mem_object byte a byte. A [evidência atualizada](../validation/mem-object-full-provider-evidence.json) identifica os provedores completos utilizados.

A [comparação normalizada](../validation/mem-object-linked-runtime.json) coincidiu nas seções e relocações examinadas, considerando as linhas de origem das etiquetas de alocação. O [ELF bruto](../validation/mem-object-linked-alloc.json) difere em .codetag.alloc_tags, .modinfo e .note.gnu.build-id. Duas etiquetas mudaram de número de linha devido aos includes acrescentados. [Duas compilações](../validation/mem-object-reproducibility.json) geraram bytes idênticos. O Kbuild avisou que o Module.symvers global estava ausente e omitiu BTF sem vmlinux. A ligação usou tabelas de versões geradas das fontes. Sem assinatura, instalação ou teste físico.

## English

The [OnePlus SM8850 C source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/firmware/qcom/si_core/xts/mem-object.c) and [Sony headers](https://github.com/sonyxperiadev/kernel/tree/8126017fb48771d916ea009a9411d9893f2d0a7e/include/linux/firmware/qcom) are pinned in the [manifest](../references/nx809j-mem-object/sources.json). Two explicit SCM includes were added and DMA_BIT_MASK(64) was replaced with ~0ULL to avoid a compiler shift warning.

The [linked module](../validation/mem-object-linked-review.json) matched 15/15 raw functions, 32/32 import CRCs and 4/4 export CRCs. Name, license, dependencies, vermagic and alias matched. All [four KCFI prefixes](../validation/mem-object-kcfi.json) matched. The [provider evidence](../validation/mem-object-provider-evidence.json) uses 24 kernel versions including module_layout, four exports from `si_core` and `si_core_async` objects, two from `qcom-scm` and two from `mem_buf_dev`. [Relinking with the full si_core_module](si-core-source-review.md) also produced the identical mem_object file. The [updated evidence](../validation/mem-object-full-provider-evidence.json) identifies the full providers used.

The [normalized comparison](../validation/mem-object-linked-runtime.json) matched inspected sections and relocations with allocation-tag source lines accounted for. The [raw ELF](../validation/mem-object-linked-alloc.json) differs in .codetag.alloc_tags, .modinfo and .note.gnu.build-id. Two tag line numbers changed due to added includes. [Two builds](../validation/mem-object-reproducibility.json) were byte-identical. Kbuild warned about the missing global Module.symvers and skipped BTF without vmlinux. Linking used source-generated version tables. No signing, installation or physical test.

## Reproduzir / Reproduce

Build the two provider objects in a new directory, then link the candidate. The public checkout is the pinned Nubia tree described in the KGSL source manifest. Use the prepared kernel output, Clang r536225 and the source-built provider modules described in the project reports.

~~~sh
bash tools/build_mem_object_review.sh "$NUBIA_CHECKOUT" "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-si-core si_core
bash tools/link_mem_object_review.sh "$NUBIA_CHECKOUT" "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-link /path/stock/mem_object.ko /path/new-si-core/si_core.o /path/new-si-core/si_core_async.o "$SCM_KO" "$MEM_BUF_KO"
~~~

Com o módulo completo / With the full provider

~~~sh
bash tools/link_mem_object_review.sh "$NUBIA_CHECKOUT" "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-link /path/stock/mem_object.ko "$SI_CORE_KO" "$SCM_KO" "$MEM_BUF_KO"
~~~
