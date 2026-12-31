# QRTR Gunyah · ligação de fontes / Source-linked build

## Português

O módulo transporta pacotes QRTR por uma fila compartilhada com Gunyah. A compilação local reproduziu 12/12 funções, 58/58 CRCs de importação e 8/8 prefixos KCFI. As seções e relocações comparadas coincidiram após normalização. Três compilações com os mapas de caminhos de depuração produziram bytes idênticos.

Os 58 CRCs vieram de 45 exportações de objetos Kbuild do kernel e 13 exportações de módulos recompilados. A distribuição dos módulos foi 5 de `gh_dbl`, 4 de `qrtr`, 3 de `gh_rm_drv` e 1 de `qcom-scm`. O [registro por símbolo](../validation/qrtr-gunyah-source-link-sources.json) e o [resumo](../validation/qrtr-gunyah-source-link-candidate.json) preservam a evidência. As fontes do kernel e seus hashes estão no [manifesto](../references/nx809j-qrtr-source-review/gunyah-kernel-sources.json). As revisões dos módulos estão nos manifestos de compilação existentes.

A cadeia usa a [variante de diagnóstico do QRTR](qrtr-stock-trace-review.md), que apresenta risco de callback após descarregamento. Ela permanece restrita à comparação offline. A igualdade dos CRCs confirma a representação de tipos usada pelo compilador. A comunicação entre máquinas virtuais, a concorrência e a aceitação pelo kernel continuam sem teste nesta etapa. Nenhum módulo foi instalado, assinado ou carregado.

[Funções](../validation/qrtr-gunyah-source-link-functions.json) · [Seções](../validation/qrtr-gunyah-source-link-runtime.json) · [CRCs](../validation/qrtr-gunyah-source-link-versions.json) · [KCFI](../validation/qrtr-gunyah-source-link-kcfi.json)

## Reprodução

Prepare Clang Android r536225 no `PATH`, o kernel e a saída Kbuild ARM64. Defina `TEST_PYTHON` como Python com pyelftools, `STOCK_DIR` como a união de originais verificados e `WORK` como uma pasta nova. O [procedimento do QRTR](qrtr-stock-trace-review.md) descreve a compilação do IPC e a preparação de `BOOT_MANIFEST`. Os caminhos de saída abaixo devem estar livres.

~~~sh
export KERNEL_SOURCE KERNEL_OUT TEST_PYTHON
export VENDOR_BOOT="$STOCK_DIR" BOOT_MANIFEST
for name in gh_dbl gh_rm_drv qcom-scm; do
  OUT="$WORK/provider-$name" bash tools/build_boot_candidate.sh "$name"
done

bash tools/build_qrtr_stock_trace_review.sh "$KERNEL_SOURCE" "$KERNEL_OUT" \
  validation/qrtr-power-review-base.json "$WORK/qrtr" \
  "$IPC_DIR/module/qcom_ipc_logging.ko" "$IPC_DIR/report.json"

"$TEST_PYTHON" tools/report_qrtr_stock_trace.py \
  --stock "$STOCK_DIR/qrtr.ko" --candidate "$WORK/qrtr/qrtr.ko" \
  --ipc "$IPC_DIR/module/qcom_ipc_logging.ko" --ipc-report "$IPC_DIR/report.json" \
  --output "$WORK/qrtr-evidence"

export PROVIDER_ROOT="$WORK" QRTR_KO="$WORK/qrtr/qrtr.ko"
export QRTR_REPORT="$WORK/qrtr-evidence/report.json"
export STOCK="$STOCK_DIR/qrtr-gunyah.ko" OUT="$WORK/gunyah"
bash tools/build_qrtr_gunyah_source_link.sh
~~~

O script copia a saída Kbuild para a pasta nova, recompila os objetos e verifica os CRCs gerados antes de vincular o consumidor. Não acessa o aparelho.

## English

The offline build matched 12/12 functions, 58/58 import CRCs and 8/8 KCFI prefixes. Compared sections and relocations matched after normalization. Three builds with debug path mapping were byte-identical.

The 58 CRCs came from 45 kernel exports and 13 exports of source-built modules. The chain uses the [QRTR diagnostic variant](qrtr-stock-trace-review.md), which has an unload-time callback risk. No module was signed, installed or loaded. Hardware communication, concurrency and kernel acceptance remain untested.
