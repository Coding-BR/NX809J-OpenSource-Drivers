# GLINK · comparação com o original / Stock comparison

## Português

A compilação de diagnóstico reverte apenas o [ajuste de limites](../references/nx809j-qcom-glink/memshare-range.patch) na cópia de trabalho. Coincidiram 50/50 funções em bytes, 39/39 prefixos KCFI, 81/81 CRCs de importação e 16/16 de exportação. As seções e relocações de execução comparadas coincidiram após normalização de ordem de funções, cadeias e registros de frame. Duas compilações independentes geraram o mesmo SHA-256. Isso comprova a comparação estática descrita, sem comprovar equivalência física ou identidade de todo o arquivo ELF.

A [variante corrigida](qcom-glink-reconstruction.md) mantém verificações de limites em `qcom_glink_prepare_da_for_cpu`. Em 10.584 casos emulados, a variante corrigida rejeitou 1.221 resultados fora da faixa aceitos pela versão de diagnóstico. Não houve diferenças inesperadas nos casos testados. Sincronização DMA e travas foram simuladas. Vida útil de mapeamentos e concorrência permanecem sem teste. A variante de diagnóstico não deve ser instalada.

Evidências [resumo](../validation/qcom-glink-stock-review-report.json), [seções](../validation/qcom-glink-stock-review-runtime.json), [CRCs](../validation/qcom-glink-stock-review-versions.json), [repetição](../validation/qcom-glink-stock-review-reproducibility.json) e [emulação](../validation/qcom-glink-stock-vs-safe-arm64.json). Nenhum módulo foi assinado, instalado ou carregado nesta revisão.

## Reprodução

Prepare o kernel ARM64, Clang Android r536225, Python com pyelftools e o IPC gerado conforme a [revisão QRTR](qrtr-stock-trace-review.md). Use caminhos absolutos e uma saída nova.

~~~sh
export KERNEL_SOURCE KERNEL_OUT TEST_PYTHON
export STOCK="$STOCK_DIR/qcom_glink.ko"
export IPC_KO="$IPC_DIR/module/qcom_ipc_logging.ko"
export IPC_REPORT="$IPC_DIR/report.json"
export OUT="$WORK/glink-stock"
bash tools/build_qcom_glink_stock_review.sh
~~~

A construção verifica os hashes das fontes e usa CRCs produzidos pelo Kbuild. Para reproduzir a emulação, compile o objeto de layout com `tools/probe_qcom_glink_memshare_layout.c` e execute `tools/test_qcom_glink_memshare_arm64.py` com o módulo de diagnóstico em `--stock`, a variante corrigida em `--candidate` e o objeto em `--layout`.

## English

The diagnostic build reverses only the memory bounds change in its working copy. All 50 function bodies, 39 KCFI prefixes, 81 import CRCs and 16 export CRCs matched. Compared runtime sections and relocations matched after normalizing function order, strings and frame records. Two independent builds had identical SHA-256 hashes. This establishes the stated static comparison, not physical equivalence or complete ELF file identity.

The corrected variant retains bounds checks in `qcom_glink_prepare_da_for_cpu`. Across 10,584 emulated cases it rejected 1,221 out-of-range results accepted by the diagnostic version. No unexpected differences occurred. DMA synchronization and locks were mocked. Mapping lifetime and concurrency remain untested. The diagnostic variant must not be installed.

The evidence and reproduction commands are linked above. No module was signed, installed or loaded in this review.
