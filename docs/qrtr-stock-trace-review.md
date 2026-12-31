# QRTR · comparação do rastreamento / Trace comparison

## Português

A variante de diagnóstico reproduziu 65/65 funções em bytes brutos, 145/145 CRCs de importação, 8/8 de exportação e 53/53 prefixos KCFI. As seções e relocações comparadas coincidiram após normalização. Duas compilações independentes produziram o mesmo SHA-256. O [resumo](../validation/qrtr-stock-trace-offline-review.json) identifica os arquivos de evidência.

O original registra a sonda de suspensão sem tratar o retorno. A saída observada não remove a sonda. Essa combinação pode deixar um callback apontando para código descarregado. **A variante de diagnóstico não deve ser carregada ou descarregada no aparelho.** A [revisão anterior](qrtr-power-review.md) mantém o tratamento de erro e a remoção com sincronização, com diferenças em duas funções. A documentação do Linux descreve a [remoção e sincronização de tracepoints](https://docs.kernel.org/6.15/trace/tracepoints.html).

A assinatura de retorno de `can_qrtr_output` foi inferida como `bool` pelo prefixo KCFI e pelo uso observado. A normalização de inteiros do compilador pode produzir o mesmo prefixo para outros tipos de oito bits. Essa evidência não determina sozinha a declaração original.

Os dois símbolos IPC usados pelo QRTR vieram de uma compilação do provedor a partir das fontes fixadas. O [relatório do IPC](../validation/qrtr-stock-trace-ipc-build.json) e os [provedores](../validation/qrtr-stock-trace-ipc-providers.json) registram a cadeia. A comparação de código e ABI não comprova aceitação pelo kernel ou funcionamento físico. Nenhum módulo foi instalado, assinado ou carregado nesta etapa.

O comparador resolve os ponteiros relativos CIE de `.eh_frame` antes de ordenar os registros. O mapa de [dados anônimos](../references/nx809j-qrtr-source-review/stock-trace-anonymous-rodata.json) identifica intervalos cujos bytes foram conferidos nos dois arquivos. As relocações continuam sendo comparadas.

## Reprodução

Use Clang Android r536225, uma saída Kbuild ARM64 preparada e Python com pyelftools. Os caminhos abaixo representam os arquivos locais de referência. A pasta de saída precisa ser nova.

~~~sh
python3 tools/make_boot_inventory_from_union.py \
  --inventory inventory/vendor_boot_only.csv --stock-dir "$STOCK_DIR" \
  --union-manifest "$STOCK_DIR/stock-union-manifest.json" --output "$BOOT_MANIFEST"

KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$KERNEL_OUT" \
VENDOR_BOOT="$STOCK_DIR" BOOT_MANIFEST="$BOOT_MANIFEST" \
TEST_PYTHON="$TEST_PYTHON" OUT="$NEW_IPC_DIR" \
  bash tools/build_boot_candidate.sh qcom_ipc_logging

bash tools/build_qrtr_stock_trace_review.sh "$KERNEL_SOURCE" "$KERNEL_OUT" \
  validation/qrtr-power-review-base.json "$NEW_QRTR_DIR" \
  "$NEW_IPC_DIR/module/qcom_ipc_logging.ko" "$NEW_IPC_DIR/report.json"

"$TEST_PYTHON" tools/report_qrtr_stock_trace.py \
  --stock "$STOCK_DIR/qrtr.ko" --candidate "$NEW_QRTR_DIR/qrtr.ko" \
  --ipc "$NEW_IPC_DIR/module/qcom_ipc_logging.ko" \
  --ipc-report "$NEW_IPC_DIR/report.json" --output "$NEW_REPORT_DIR"

"$TEST_PYTHON" tests/test_qrtr_stock_trace_review.py
~~~

O script confere o hash e os resultados do relatório IPC e usa suas exportações. A variante é exclusivamente para comparação local.

## English

The diagnostic variant matched 65/65 raw function bodies, 145/145 import CRCs, 8/8 export CRCs and 53/53 KCFI prefixes. Compared sections and relocations matched after normalization. Two independent builds were byte-identical.

The observed stock exit path does not unregister the suspend probe. This can leave a callback pointing into unloaded code. **Do not load or unload this diagnostic variant on the device.** The [earlier review](qrtr-power-review.md) retains error handling and synchronized cleanup, with differences in two functions.

The Boolean return type is inferred from the KCFI prefix and observed use. Other eight-bit types can share the normalized prefix. The IPC imports now come from source-built exports. Hardware behavior and kernel acceptance remain untested. No module was signed, installed or loaded in this round.
