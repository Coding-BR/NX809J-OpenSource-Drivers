# QRTR SMD e GLINK · comparação de fontes / Source-linked comparison

## Português

O QRTR SMD coincidiu em 6/6 funções, 23/23 CRCs de importação, 6/6 prefixos KCFI e nas seções e relocações comparadas. Duas compilações em pastas novas produziram bytes idênticos. Dos 23 CRCs, 18 vieram de objetos Kbuild, quatro de QRTR e um de GLINK. Os [símbolos e suas origens](../validation/qrtr-smd-source-link-sources.json) e o [resumo](../validation/qrtr-smd-source-link-candidate.json) registram a comparação.

O GLINK foi recompilado com 79 CRCs de objetos do kernel e dois do IPC. Coincidiram 49/50 funções e 81/81 CRCs de importação e 16/16 de exportação. A função `qcom_glink_is_wakeup`, usada pelo SMD, coincide em bytes, chamadas externas, KCFI e CRC. A função `qcom_glink_prepare_da_for_cpu` mantém a correção de limites de memória documentada anteriormente. A comparação integral do runtime do GLINK permanece diferente. [Relatório](../validation/qcom-glink-source-link-report.json) · [Origens](../validation/qcom-glink-source-link-sources.json) · [Revisão dos limites](qcom-glink-reconstruction.md).

O QRTR usado na ligação é a [variante de diagnóstico](qrtr-stock-trace-review.md), com risco de callback após descarregamento. Nenhum módulo foi instalado, assinado ou carregado. A aceitação pelo kernel, a comunicação física e a concorrência continuam sem teste.

## Reprodução

Prepare Clang Android r536225, Kbuild ARM64 e Python com pyelftools. Use saídas novas. O [procedimento QRTR](qrtr-stock-trace-review.md) prepara o IPC e o QRTR com seus relatórios.

~~~sh
export KERNEL_SOURCE KERNEL_OUT TEST_PYTHON
export IPC_KO="$IPC_DIR/module/qcom_ipc_logging.ko" IPC_REPORT="$IPC_DIR/report.json"
export STOCK="$STOCK_DIR/qcom_glink.ko" OUT="$WORK/glink"
bash tools/build_qcom_glink_source_link.sh

export QRTR_KO="$QRTR_DIR/qrtr.ko" QRTR_REPORT="$QRTR_REPORT_FILE"
export GLINK_KO="$WORK/glink/module/qcom_glink.ko"
export GLINK_REPORT="$WORK/glink/evidence/report.json"
export STOCK="$STOCK_DIR/qrtr-smd.ko" OUT="$WORK/smd"
bash tools/build_qrtr_smd_source_link.sh
~~~

Os manifestos [GLINK](../references/nx809j-qcom-glink/sources.json), [kernel do GLINK](../references/nx809j-qrtr-source-review/glink-kernel-sources.json), [kernel do SMD](../references/nx809j-qrtr-source-review/smd-kernel-sources.json) e [fontes locais do SMD](../references/nx809j-qrtr-source-review/smd-local-sources.json) fixam os insumos.

## English

QRTR SMD matched 6/6 functions, 23/23 import CRCs, 6/6 KCFI prefixes and the compared sections and relocations. Two clean builds were byte-identical. The CRCs came from 18 kernel exports, four QRTR exports and one GLINK export.

GLINK matched 49/50 functions and all 81 import and 16 export CRCs. The wakeup export used by SMD matched in code, external calls, KCFI and CRC. The memory bounds correction remains in place, so full GLINK runtime comparison differs. The QRTR diagnostic has an unload-time callback risk. No modules were signed, installed or loaded. Hardware behavior and kernel acceptance remain untested.
