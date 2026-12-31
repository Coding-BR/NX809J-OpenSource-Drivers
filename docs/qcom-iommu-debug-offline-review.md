# qcom_iommu_debug — revisão offline / offline review

## Português

A candidata usa o código GPL do [LineageOS SM8750](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/0c291cd487148e88a90cae373f029d88172caec0/drivers/iommu), com ajustes para a API de remoção de drivers do Linux 6.12, inclusão explícita de cabeçalho e substituição de `no_llseek` por `NULL`. O [manifesto](../references/nx809j-qcom-iommu-debug/sources.json) fixa as fontes e seus hashes. O [patch](../references/nx809j-qcom-iommu-debug/adaptation.patch) registra os ajustes.

As 36 funções coincidiram byte a byte na comparação de símbolos. Os 83 CRCs de importação coincidiram com os valores gerados de fontes, incluindo `module_layout`. Foram usados 82 símbolos do kernel e uma exportação do objeto fonte de `qcom_iommu_util`. Os metadados selecionados e as seções e relocações de execução comparadas também coincidiram. Duas compilações independentes coincidiram na comparação normalizada, embora os arquivos completos tenham hashes diferentes. Os [resultados](../validation/qcom-iommu-debug-source-candidate.json) e as [comparações](../validation/qcom-iommu-debug-source/) registram o escopo.

O teste é offline. O provedor IOMMU foi compilado como objeto para gerar seu CRC direto. Seu comportamento transitivo e o funcionamento no aparelho continuam sem validação nesta revisão. Não houve assinatura, instalação ou teste no smartphone.

## English

The candidate uses GPL [LineageOS SM8750 source](https://github.com/LineageOS/android_kernel_qcom_sm8750/tree/0c291cd487148e88a90cae373f029d88172caec0/drivers/iommu), with Linux 6.12 removal API, explicit header and `no_llseek` compatibility changes. The [manifest](../references/nx809j-qcom-iommu-debug/sources.json) pins sources and hashes. The [patch](../references/nx809j-qcom-iommu-debug/adaptation.patch) records the changes.

All 36 function bodies matched byte for byte. All 83 import CRCs matched source-generated values, including `module_layout`. The direct providers were 82 kernel symbols and one export from a source-built `qcom_iommu_util` object. Selected metadata and compared runtime sections and relocations also matched. Two independent builds matched under normalized runtime comparison, with different complete-file hashes.

This is an offline result. Transitive provider behavior and device operation remain unverified. No signing, installation or phone test was performed.

## Reprodução / Reproduction

Use a prepared ARM64 kernel output, the pinned Clang r536225 toolchain, Python with pyelftools, and a local copy of the original module. Use a new output path without spaces or parentheses.

~~~sh
python3 tools/build_qcom_iommu_debug_review.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$STOCK_DIR/qcom_iommu_debug.ko" --output "$NEW_DIR"
~~~

The restricted Kbuild symbol table is generated from source objects. The provider's modpost step permits unresolved transitive imports for this offline CRC check. The global kernel `Module.symvers` is not required by this procedure.
