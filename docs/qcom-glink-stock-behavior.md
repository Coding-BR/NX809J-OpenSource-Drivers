# GLINK · comparação do cálculo de endereço DMA

A revisão isolada do cálculo de endereço de `qcom_glink_prepare_da_for_cpu` reproduziu 792 cenários ARM64 simulados do original. Duas compilações de diagnóstico produziram o mesmo ELF. Coincidiram 49/50 corpos brutos, os CRCs de exportação e 15 marcas KCFI. A função restante difere em duas instruções consecutivas. A original usa SUB/TBNZ e a candidata usa SUBS/B.MI para testar o mesmo bit de sinal e saltar ao mesmo destino. O runtime normalizado continua divergente no texto executável.

O cálculo original trunca a diferença a 32 bits e pode aceitar endereços ou comprimentos com retorno aritmético. A [candidata existente](../drivers/qcom_glink/qcom_glink_memshare.c) mantém verificações de limites mais restritivas. A variante comparativa permanece isolada e não deve ser instalada. A simulação usa serviços DMA e travas simulados. O `vermagic` diagnóstico também difere do original. Nenhum telefone foi acessado.

[Fontes e patch](../references/nx809j-qcom-glink-stock-behavior/SOURCE.md) · [Auditoria](../validation/qcom-glink-stock-behavior/audit.json) · [Instruções e simulação](../validation/qcom-glink-stock-behavior/behavior.json) · [Runtime](../validation/qcom-glink-stock-behavior/runtime.json)

## Reprodução

Prepare o cache de `qcom_ipc_logging` e o ambiente conforme a [revisão de áudio](audio-gpr-spf-adsp-source-offline.md#reprodução). Com `K`, `BASE`, `STOCK`, `PY`, `CACHE`, `OUT` e `LAYOUT` definidos, compile o objeto de layout com `tools/probe_qcom_glink_memshare_layout.c` conforme a [revisão GLINK](qcom-glink-stock-review.md).

```bash
"$PY" tools/build_source_diagnostic.py --kernel-source "$K" --kernel-out "$BASE" \
  --stock "$STOCK/qcom_glink.ko" --test-python "$PY" --output "$OUT/diagnostic" \
  --module qcom_glink --reference nx809j-qcom-glink-stock-behavior \
  --provider-directory "$STOCK" --provider-cache "$CACHE" --prepared-kernel
"$PY" tools/test_qcom_glink_stock_behavior.py --stock "$STOCK/qcom_glink.ko" \
  --candidate "$OUT/diagnostic/module/qcom_glink.ko" --layout "$LAYOUT"
```

# English

The isolated comparison variant matched 792 simulated cases. Two diagnostic builds produced identical ELF files. One function differs in two instructions, and normalized runtime still differs. Stock arithmetic can wrap. The existing stricter candidate is preserved. The comparison variant is unsuitable for installation. No phone was accessed.
