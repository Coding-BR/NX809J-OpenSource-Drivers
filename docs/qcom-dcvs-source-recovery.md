# Qualcomm DCVS

## Português

[qcom-dcvs](../references/nx809j-boot-candidates/qcom-dcvs.json) coincidiu offline em 69/69 funções, 68/68 CRCs de importação, 27/27 de exportação e no layout selecionado. A compilação reúne os arquivos DCVS, EPSS, ICC e trace da revisão OnePlus SM8850 registrada no manifesto. O provedor `dcvs_fp` foi recompilado de fonte. Dos CRCs importados, 67 vieram do kernel e um de `dcvs_fp`.

O [relatório](../validation/boot-qcom-dcvs-candidate.json) registra a comparação. Os símbolos de rastreamento BPF usam o objeto Kbuild de `kernel/trace/bpf_trace.c`. Nenhum módulo foi assinado, instalado ou carregado. O comportamento do hardware permanece sem teste.

## English

[qcom-dcvs](../references/nx809j-boot-candidates/qcom-dcvs.json) matched 69/69 functions, 68/68 import CRCs, 27/27 export CRCs and selected layout checks offline. The build combines DCVS, EPSS, ICC and trace files from the pinned OnePlus SM8850 revision. The `dcvs_fp` provider was rebuilt from source. The kernel supplied 67 import CRCs and `dcvs_fp` supplied one.

The [report](../validation/boot-qcom-dcvs-candidate.json) records the comparison. BPF trace symbols use the Kbuild object for `kernel/trace/bpf_trace.c`. No module was signed, installed or loaded. Hardware behavior remains untested.
