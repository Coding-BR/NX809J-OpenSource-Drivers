# KGSL · fontes alternativas e CRCs / Alternative sources and CRCs

## Português

A candidata Nubia com HFI v2 permanece como base de trabalho. Duas revisões públicas do CodeLinaro foram compiladas para ARM64 com o perfil Canoe e ajustes locais de compatibilidade. As revisões e hashes estão no [manifesto](../references/nx809j-kgsl-linaro/sources.json). O [comparativo](../validation/kgsl-linaro-comparison.json) encontrou 1.129 coincidências brutas em cada revisão CodeLinaro, ante 1.275 na base Nubia. A comparação considera nome, tamanho e bytes de função, incluindo relocações. O resultado não demonstra equivalência funcional.

A busca de provedores do kernel foi ampliada com fontes de rastreamento, reinicialização, árvore de dispositivos e mensagens do dispositivo. O [relatório do kernel](../validation/kgsl-kernel-crc-expanded.json) registra **441 CRCs coincidentes**, ante 429 no levantamento anterior. Os arquivos e hashes estão fixados no [mapa de fontes](../references/nx809j-kgsl-nubia/kernel-export-candidates.json).

A [auditoria de provedores](../validation/kgsl-provider-coverage.json) encontrou mais 30 CRCs coincidentes nas exportações dos módulos compilados de SYNX, IFAS, socinfo, DCVS, SCM, memória e relógios e estatísticas. A proveniência e as limitações de cada módulo constam das respectivas revisões do projeto. Um objeto de [msm_performance](msm-performance-source-review.md) acrescentou um CRC coincidente para `msm_perf_events_update`. Os 472 resultados cobrem parte das 474 versões esperadas para os símbolos indefinidos da candidata. Permanecem dois CRCs divergentes no kernel preparado, de `sched_set_fifo` e `set_user_nice`. Há 21 símbolos sem versão correspondente nas importações do original. O conjunto de importações da candidata também difere do original.

A ligação final do KGSL, as exportações, o KCFI, o comportamento e o hardware continuam sem validação completa. Nenhum módulo foi instalado ou assinado.

## English

The Nubia HFI v2 candidate remains the working base. Two public CodeLinaro revisions compiled for ARM64 with the Canoe profile and local compatibility adjustments. The [manifest](../references/nx809j-kgsl-linaro/sources.json) records revisions and hashes. The [comparison](../validation/kgsl-linaro-comparison.json) found 1,129 raw matches for each CodeLinaro revision, versus 1,275 for Nubia. Function name, size and bytes are compared, including relocations. This does not establish functional equivalence.

The kernel provider search was expanded to trace, reset, device-tree and device logging sources. The [kernel report](../validation/kgsl-kernel-crc-expanded.json) records **441 matching CRCs**, up from 429. Source paths and hashes are pinned in the [source map](../references/nx809j-kgsl-nubia/kernel-export-candidates.json).

The [provider audit](../validation/kgsl-provider-coverage.json) found 30 additional matching CRCs in exports of previously compiled SYNX, IFAS, socinfo, DCVS, SCM, memory, clock and statistics modules. Their source reviews document provenance and limitations. A [msm_performance](msm-performance-source-review.md) source object adds one matching CRC for `msm_perf_events_update`. The 472 matches cover part of the 474 expected versions for candidate undefined symbols. Two remain unresolved: `sched_set_fifo` and `set_user_nice` differ in the prepared kernel. Another 21 symbols have no corresponding stock import version. Candidate imports also differ from stock.

Final KGSL linking, exports, KCFI, behavior and hardware remain incompletely validated. No module was installed or signed.

## Reproduzir / Reproduce

~~~sh
bash tools/build_kgsl_linaro_review.sh "$LINARO_CHECKOUT" "$NUBIA_CHECKOUT" \
  "$KERNEL_SOURCE" "$KERNEL_OUT" /path/new-output 16.0.r15
python3 tools/collect_kernel_import_crc.py "$KERNEL_SOURCE" "$KERNEL_OUT" \
  /path/nubia/msm_kgsl.o /path/stock/msm_kgsl.ko /path/kernel-report.json \
  --build --build-log /path/kernel-build.log
python3 tools/audit_kgsl_provider_coverage.py --candidate /path/nubia/msm_kgsl.o \
  --stock /path/stock/msm_kgsl.ko --kernel-report /path/kernel-report.json \
  --output /path/coverage.json --provider /path/source-built-provider.ko \
  --object-provider /path/msm_performance.o --kernel-build "$KERNEL_OUT"
~~~

Repita `--provider` para cada módulo de fonte. Objetos exigem os arquivos `.cmd` gerados pelo Kbuild. / Objects require their Kbuild-generated `.cmd` files. A ferramenta compara CRCs e registra hashes dos módulos fornecidos. / Repeat `--provider` for each source-built module. The tool compares CRCs and records supplied module hashes.
