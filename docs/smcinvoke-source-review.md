# smcinvoke_dlkm · revisão offline / offline review

## Português

A [fonte pública Nubia](../references/nx809j-smcinvoke/sources.json) está fixada na revisão efee6f411184886b0fbdaf63fc9db36b3ed96036. O manifesto registra arquivos, licenças, hashes e adaptações. A configuração usa SI Core, QSEECOM Proxy e QSEECOM Compat. Foi acrescentado o include de mod_devicetable e o cabeçalho de trace passou a usar o caminho local. A ordem dos objetos foi ajustada à disposição do original.

O [módulo ligado](../validation/smcinvoke-linked-review.json) coincidiu em **103/103 funções brutas, 82/82 CRCs de importação e 2/2 de exportação**. Os [dois KCFI](../validation/smcinvoke-kcfi.json) coincidiram. Nome, licença, dependências, vermagic e alias coincidiram. A [tabela de provedores](../validation/smcinvoke-provider-evidence.json) contém 72 versões do kernel, incluindo module_layout, e dez exportações dos módulos de fonte si_core_module, mem_object, qcom-scm e qseecom_proxy.

A [comparação normalizada](../validation/smcinvoke-linked-runtime.json) passou nas seções e relocações examinadas. O [ELF bruto](../validation/smcinvoke-linked-alloc.json) difere em .codetag.alloc_tags, .modinfo e .note.gnu.build-id. Dez números de linha das etiquetas mudaram devido ao include acrescentado. Kbuild avisou sobre a ausência do Module.symvers global e omitiu BTF sem vmlinux. [Duas compilações](../validation/smcinvoke-reproducibility.json) produziram bytes idênticos. A cópia assinada passou por um [ensaio posterior](smcinvoke-device-preflight.md), restaurado após divergência do Build ID em execução.

## English

The [public Nubia source](../references/nx809j-smcinvoke/sources.json) is pinned at efee6f411184886b0fbdaf63fc9db36b3ed96036. The manifest records files, licenses, hashes and adaptations. The configuration uses SI Core, QSEECOM Proxy and QSEECOM Compat. An explicit mod_devicetable include was added and the trace header uses the local path. Object order was aligned with the original layout.

The [linked module](../validation/smcinvoke-linked-review.json) matched **103/103 raw functions, 82/82 import CRCs and 2/2 export CRCs**. Both [KCFI prefixes](../validation/smcinvoke-kcfi.json) matched. Name, license, dependencies, vermagic and alias matched. The [provider table](../validation/smcinvoke-provider-evidence.json) contains 72 kernel versions including module_layout and ten exports from source-built si_core_module, mem_object, qcom-scm and qseecom_proxy.

The [normalized comparison](../validation/smcinvoke-linked-runtime.json) passed for inspected sections and relocations. The [raw ELF](../validation/smcinvoke-linked-alloc.json) differs in .codetag.alloc_tags, .modinfo and .note.gnu.build-id. Ten allocation-tag line numbers changed due to the added include. Kbuild warned about the missing global Module.symvers and skipped BTF without vmlinux. [Two builds](../validation/smcinvoke-reproducibility.json) were byte-identical. The signed copy underwent a [later trial](smcinvoke-device-preflight.md), restored after the running Build ID differed.

## Reproduzir / Reproduce

~~~sh
bash tools/link_smcinvoke_review.sh "$NUBIA_CHECKOUT" "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-output /path/stock/smcinvoke_dlkm.ko "$SI_CORE_KO" "$MEM_OBJECT_KO" "$SCM_KO" "$QSEECOM_PROXY_KO"
~~~

Use Clang r536225, kmod e Python com pyelftools. / Use Clang r536225, kmod and Python with pyelftools. O checkout Nubia deve corresponder ao manifesto KGSL. / The Nubia checkout must match the KGSL manifest.

A [rodada posterior de preparo](smcinvoke-device-preflight.md) assinou uma cópia e verificou as imagens locais. O ensaio posterior foi restaurado após a divergência de identidade. / The [later trial](smcinvoke-device-preflight.md) was restored after the identity mismatch.
