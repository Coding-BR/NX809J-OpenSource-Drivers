# hdcp_qseecom_dlkm · revisão offline / offline review

## Português

As [fontes fixadas](../references/nx809j-hdcp/sources.json) combinam o código Nubia com o cabeçalho `hdcp_qseecom.h` OnePlus. O cabeçalho Nubia colocava `request` antes de `timeout` e produziu diferenças em 18 funções. O layout OnePlus correspondeu aos bytes das funções originais. A ordem dos objetos foi alinhada ao original.

O [módulo ligado](../validation/hdcp-linked-review.json) coincidiu em **78/78 funções brutas, 22/22 CRCs de importação e 16/16 de exportação**. Os [16 KCFI](../validation/hdcp-kcfi.json) coincidiram. Nome, licença, dependências, vermagic e alias coincidiram. A [tabela de provedores](../validation/hdcp-provider-evidence.json) usa 16 versões do kernel, incluindo module_layout, e seis exportações dos módulos de fonte smcinvoke_dlkm, qcom-scm e qseecom_proxy.

A [comparação normalizada](../validation/hdcp-linked-runtime.json) passou nas seções e relocações examinadas. O [ELF bruto](../validation/hdcp-linked-alloc.json) difere em .modinfo e .note.gnu.build-id. [Duas compilações](../validation/hdcp-reproducibility.json) produziram bytes idênticos. Kbuild avisou sobre a ausência do Module.symvers global e omitiu BTF sem vmlinux. Nenhum módulo foi assinado, instalado ou testado no aparelho.

## English

The [pinned sources](../references/nx809j-hdcp/sources.json) combine Nubia code with the OnePlus `hdcp_qseecom.h` header. The Nubia header placed `request` before `timeout` and produced differences in 18 functions. The OnePlus layout matched the original function bytes. Object order was aligned to the original.

The [linked module](../validation/hdcp-linked-review.json) matched **78/78 raw functions, 22/22 import CRCs and 16/16 export CRCs**. All [16 KCFI prefixes](../validation/hdcp-kcfi.json) matched. Name, license, dependencies, vermagic and alias matched. The [provider table](../validation/hdcp-provider-evidence.json) uses 16 kernel versions including module_layout and six exports from source-built smcinvoke_dlkm, qcom-scm and qseecom_proxy.

The [normalized comparison](../validation/hdcp-linked-runtime.json) passed for inspected sections and relocations. The [raw ELF](../validation/hdcp-linked-alloc.json) differs in .modinfo and .note.gnu.build-id. [Two builds](../validation/hdcp-reproducibility.json) were byte-identical. Kbuild warned about the missing global Module.symvers and skipped BTF without vmlinux. No signing, installation or device testing took place.

## Reproduzir / Reproduce

~~~sh
bash tools/link_hdcp_review.sh "$NUBIA_CHECKOUT" "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-output /path/stock/hdcp_qseecom_dlkm.ko "$SMCINVOKE_KO" "$SCM_KO" "$QSEECOM_PROXY_KO"
~~~

Use Clang r536225, kmod e Python com pyelftools. / Use Clang r536225, kmod and Python with pyelftools.
