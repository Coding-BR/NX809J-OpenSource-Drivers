# msm_performance · fonte candidata / source candidate

## Português

A [fonte pública](../references/nx809j-msm-performance/sources.json) vem do kernel LineageOS para SM8750, revisão `72e3d31ff9df3fab362070468bb2d15961610fb5`. Os cinco arquivos preservam os hashes e avisos de licença da origem. A relação de fonte com o fabricante do NX809J não foi confirmada.

O [objeto ARM64](../validation/msm-performance-summary.json) apresentou 18/23 funções brutas coincidentes por nome, tamanho e bytes. A compilação gerou o CRC de exportação `0xbeb2e3f3` para `msm_perf_events_update`, igual ao original. O modpost confirmou a exportação GPL. Essa evidência foi usada na [auditoria do KGSL](kgsl-provider-coverage.md).

Dos 52 símbolos indefinidos da candidata, 48 têm CRC coincidente em fontes do kernel. Os quatro restantes são os dois notificadores de core control, `qcom_pmu_event_supported` e `qcom_pmu_read`. A [auditoria](../validation/msm-performance-kernel-crc.json) registra os nomes e versões. A configuração diagnóstica habilita WALT e PMU. O módulo ainda precisa de ligação e validação de dependências, KCFI e comportamento. Nenhum módulo foi instalado ou assinado.

## English

The [public source](../references/nx809j-msm-performance/sources.json) is from the LineageOS SM8750 kernel at revision `72e3d31ff9df3fab362070468bb2d15961610fb5`. Five files retain their source hashes and license notices. NX809J manufacturer provenance is unconfirmed.

The [ARM64 object](../validation/msm-performance-summary.json) matched 18/23 function symbols by name, size and raw bytes. The build generated export CRC `0xbeb2e3f3` for `msm_perf_events_update`, matching stock. Modpost confirmed the GPL export. This evidence is included in the [KGSL audit](kgsl-provider-coverage.md).

Of 52 undefined candidate symbols, 48 have matching kernel-source CRCs. The remaining four are two core-control notifiers, `qcom_pmu_event_supported` and `qcom_pmu_read`. The [audit](../validation/msm-performance-kernel-crc.json) records their versions. The diagnostic profile enables WALT and PMU. Module linking, dependency, KCFI and behavior validation remain pending. No installation or signing.

## Reproduzir / Reproduce

~~~sh
bash tools/build_msm_performance_review.sh "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-output
python3 tools/collect_kernel_import_crc.py "$KERNEL_SOURCE" "$KERNEL_OUT" \
  /path/new-output/msm_performance.o /path/stock/msm_performance.ko \
  /path/report.json --build --build-log /path/kernel-build.log
~~~

O compilador ARM64 e as ferramentas Kbuild devem estar no PATH. / The ARM64 compiler and Kbuild tools must be on PATH.

O CRC de `cpu_scale` veio de [arch_topology.c](../references/nx809j-msm-performance/kernel-providers.json). / The `cpu_scale` CRC came from the pinned kernel topology source.
