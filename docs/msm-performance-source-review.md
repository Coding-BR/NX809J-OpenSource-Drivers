# msm_performance · ligação offline / offline link

## Português

A [fonte C OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/msm_performance.c) foi fixada na revisão d56830f69fa7cdda22716d65c8a7c89848938cf2. Os cabeçalhos vêm da árvore pública LineageOS SM8750. O [manifesto](../references/nx809j-msm-performance/sources.json) registra arquivos, hashes e origens. A [comparação de fontes](../validation/msm-performance-source-comparison.json) encontrou 23/23 funções brutas coincidentes com a fonte OnePlus e 18/23 com a fonte C LineageOS.

O módulo [ligado offline](../validation/msm-performance-linked-review.json) coincidiu em **53/53 CRCs de importação, 1/1 de exportação e 1/1 KCFI**. Nome, licença, dependências, vermagic e alias coincidiram. A [tabela de provedores](../validation/msm-performance-provider-evidence.json) inclui 49 versões do kernel, contando module_layout, e quatro de objetos compilados de [WALT](sched-walt-source-review.md) e [PMU](offline-llcc-pmu-core-sources.md). Os módulos completos desses provedores permanecem sem validação nesta etapa.

A [comparação normalizada de runtime](../validation/msm-performance-linked-runtime.json) coincidiu nas seções e relocações examinadas após mapear o caminho de compilação e dois nomes de etiquetas gerados pelo compilador. O [comparativo ELF bruto](../validation/msm-performance-linked-alloc.json) ainda difere em .modinfo e .note.gnu.build-id. Duas compilações independentes geraram o mesmo SHA-256, conforme a [reprodução](../validation/msm-performance-oneplus-reproducibility.json). O resultado não comprova funcionamento no aparelho. O Kbuild avisou sobre a ausência do Module.symvers global e omitiu BTF sem vmlinux. Nenhum módulo foi instalado ou assinado.

## English

The [OnePlus SM8850 C source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/msm_performance.c) is pinned at d56830f69fa7cdda22716d65c8a7c89848938cf2. Headers come from the public LineageOS SM8750 tree. The [manifest](../references/nx809j-msm-performance/sources.json) records file hashes and origins. The [source comparison](../validation/msm-performance-source-comparison.json) found 23/23 raw function matches with OnePlus and 18/23 with the LineageOS C source.

The [offline linked module](../validation/msm-performance-linked-review.json) matched **53/53 import CRCs, 1/1 export CRC and 1/1 KCFI**. Name, license, dependencies, vermagic and aliases matched. The [provider table](../validation/msm-performance-provider-evidence.json) includes 49 kernel versions, including module_layout, and four exports from compiled [WALT](sched-walt-source-review.md) and [PMU](offline-llcc-pmu-core-sources.md) objects. Full provider modules remain unverified in this stage.

The [normalized runtime comparison](../validation/msm-performance-linked-runtime.json) matched the inspected sections and relocations after mapping the build path and two compiler-generated tag names. The [raw ELF comparison](../validation/msm-performance-linked-alloc.json) still differs in .modinfo and .note.gnu.build-id. Two independent builds produced the same SHA-256, as recorded in the [reproducibility report](../validation/msm-performance-oneplus-reproducibility.json). Device operation remains unverified. Kbuild warned about the missing global Module.symvers and skipped BTF without vmlinux. No installation or signing.

## Reproduzir / Reproduce

Prepare the WALT object using the linked review and the PMU object using the pinned source in drivers/qcom-pmu-lib. The PMU profile enables CONFIG_QTI_SCMI_VENDOR_PROTOCOL, CONFIG_QCOM_LLCC_PMU, CONFIG_QCOM_PMU_LIB and CONFIG_QTI_QCOM_SCMI_CLIENT.

~~~sh
bash tools/link_msm_performance_review.sh "$KERNEL_SOURCE" "$KERNEL_OUT"   /path/new-output /path/stock/msm_performance.ko "$CORE_CTL_OBJECT" "$PMU_OBJECT"
python3 tools/report_msm_performance_review.py --stock /path/stock/msm_performance.ko   --candidate /path/new-output/module/msm_performance.ko --output /path/linked-review.json
python3 tools/compare_module_runtime.py --stock /path/stock/msm_performance.ko   --candidate /path/new-output/module/msm_performance.ko --named-bss --codetag-lines   --symbol-map references/nx809j-msm-performance/symbol-map.json
~~~

The symbol map records the observed compiler-generated allocation-tag suffixes. Check the names again if the toolchain changes. / Confira os nomes das etiquetas geradas pelo compilador se a ferramenta mudar.
