# GLINK SPSS · revisão offline

O `qcom_glink_spss` foi recompilado duas vezes com ELF idêntico. Coincidiram 13/13 corpos brutos, 40/40 CRCs de importação, 2/2 exportações, 2/2 marcas KCFI e o runtime normalizado. Dez verificações de FIFO passaram em simulação. Os metadados selecionados coincidiram.

Dos 40 CRCs, 33 vieram de fontes do kernel e sete de provedores recompilados. O provedor GLINK mantém uma diferença em `qcom_glink_prepare_da_for_cpu`. As quatro funções GLINK importadas pelo SPSS coincidiram individualmente em bytes e desvios diretos. A cadeia permanece parcial. Comunicação física e recuperação do SPSS seguem sem validação. Nenhum telefone foi acessado.

O comparador permite a exceção apenas quando o manifesto do alvo lista as funções divergentes. Ele recalcula as comparações dos ELF e exige correspondência das funções importadas. O provedor GLINK usado conserva os limites DMA restritivos. A [variante de pesquisa](qcom-glink-stock-behavior.md) fica separada.

[Fontes](../references/nx809j-qcom-glink-spss-source-partial/SOURCE.md) · [Auditoria](../validation/qcom-glink-spss-source-review/audit.json) · [Funções](../validation/qcom-glink-spss-source-review/functions.json) · [Runtime](../validation/qcom-glink-spss-source-review/runtime.json) · [Provedores](../validation/qcom-glink-spss-source-review/providers.json)

## Reprodução

Prepare `qcom_ipc_logging`, `qcom_glink` e `smem` no cache com os manifestos `nx809j-qcom-ipc-logging-source-abi`, `nx809j-qcom-glink-source-partial` e `nx809j-smem-source-abi`. Use o ambiente da [revisão de áudio](audio-gpr-spf-adsp-source-offline.md#reprodução). Com `K`, `BASE`, `STOCK`, `PY`, `CACHE` e `OUT` definidos, use uma saída nova.

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/qcom_glink_spss.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module qcom_glink_spss --reference nx809j-qcom-glink-spss-source-partial \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/rebuild_source_linked_preflight.py --kernel-source "$K" \
  --diagnostic "$OUT/diagnostic" --stock "$STOCK/qcom_glink_spss.ko" \
  --module qcom_glink_spss --reference nx809j-qcom-glink-spss-source-partial \
  --provider "qcom_glink=$CACHE/qcom_glink" --provider "smem=$CACHE/smem" \
  --output "$OUT/version-correct"
"$PY" tools/test_vendor_offline.py qcom_glink_spss
```

# English

Two identical builds matched 13 raw function bodies, 40 import CRCs, two exports, two KCFI tags and normalized runtime. Ten FIFO checks passed in simulation. The GLINK provider remains partial. Its four imported functions match individually. Physical SPSS communication and recovery remain unverified. No phone was accessed.
