# si_core_module · revisão offline / offline review

## Português

A [fonte OnePlus SM8850](../references/nx809j-si-core/sources.json) foi fixada na revisão d56830f69fa7cdda22716d65c8a7c89848938cf2. O manifesto registra as origens e os hashes dos arquivos. O cabeçalho OnePlus de `qtee_shm` tem `paddr` antes de `vaddr`. A variante Nubia usa a ordem inversa e gerou três CRCs de exportação diferentes. A versão selecionada coincidiu nos nove CRCs. Foram acrescentados includes explícitos e usado o cabeçalho SCM fixado. A ordem dos objetos em Kbuild foi alinhada à disposição observada no original.

O [módulo ligado](../validation/si-core-linked-review.json) coincidiu em **68/68 funções brutas, 70/70 CRCs de importação e 9/9 de exportação**. Os [nove KCFI](../validation/si-core-kcfi.json) coincidiram. Nome, licença, dependências, vermagic e alias coincidiram. A [tabela de provedores](../validation/si-core-provider-evidence.json) inclui 65 versões do kernel, contando module_layout, e cinco exportações dos módulos de fonte qcom-scm e qseecom_proxy.

A [comparação normalizada](../validation/si-core-linked-runtime.json) passou nas seções e relocações examinadas. O [ELF bruto](../validation/si-core-linked-alloc.json) difere em .codetag.alloc_tags, .modinfo e .note.gnu.build-id. Uma linha de etiqueta de alocação mudou devido ao include acrescentado. [Duas compilações](../validation/si-core-reproducibility.json) produziram bytes idênticos. Kbuild avisou sobre o Module.symvers global ausente e omitiu BTF sem vmlinux. Nenhuma assinatura, instalação ou teste físico foi realizado.

## English

The [OnePlus SM8850 source](../references/nx809j-si-core/sources.json) is pinned at d56830f69fa7cdda22716d65c8a7c89848938cf2. The manifest records file origins and hashes. The OnePlus `qtee_shm` header places `paddr` before `vaddr`. The Nubia variant reverses them and produced three different export CRCs. The selected version matched all nine. Explicit includes were added and the pinned SCM header was used. Kbuild object order was aligned to the original layout.

The [linked module](../validation/si-core-linked-review.json) matched **68/68 raw functions, 70/70 import CRCs and 9/9 export CRCs**. All [nine KCFI prefixes](../validation/si-core-kcfi.json) matched. Name, license, dependencies, vermagic and alias matched. The [provider table](../validation/si-core-provider-evidence.json) includes 65 kernel versions including module_layout and five exports from source-built qcom-scm and qseecom_proxy.

The [normalized comparison](../validation/si-core-linked-runtime.json) passed for inspected sections and relocations. The [raw ELF](../validation/si-core-linked-alloc.json) differs in .codetag.alloc_tags, .modinfo and .note.gnu.build-id. One allocation-tag line number changed due to the added include. [Two builds](../validation/si-core-reproducibility.json) were byte-identical. Kbuild warned about the missing global Module.symvers and skipped BTF without vmlinux. No signing, installation or physical testing took place.

## Reproduzir / Reproduce

~~~sh
bash tools/link_si_core_review.sh "$NUBIA_CHECKOUT" "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-output /path/stock/si_core_module.ko "$SCM_KO" "$QSEECOM_PROXY_KO"
~~~

Use o ambiente Clang r536225, kmod e Python com pyelftools. O checkout Nubia deve corresponder ao manifesto KGSL. / Use Clang r536225, kmod and Python with pyelftools. The Nubia checkout must match the KGSL manifest.
