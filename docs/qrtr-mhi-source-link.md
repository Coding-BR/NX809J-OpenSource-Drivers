# QRTR MHI · ligação com MHI reconstruído / Source-linked MHI

## Português

O QRTR MHI foi recompilado com os provedores reconstruídos. Coincidiram 9/9 funções, 9/9 prefixos KCFI, 25/25 CRCs de importação e as seções e relocações comparadas. Duas compilações independentes geraram o mesmo SHA-256. Os 25 CRCs vieram de 17 exportações do kernel, cinco do [MHI](mhi-host-source-review.md) e três do QRTR.

Treze cenários emulados coincidiram, incluindo envio, repetição, erros, recepção, remoção e suspensão. O provedor QRTR usado é a [variante de diagnóstico](qrtr-stock-trace-review.md), com risco ao descarregar. No QRTR MHI original, uma conclusão concorrente pode ser perdida entre a tentativa de envio e a reinicialização da conclusão. Os testes não cobrem essa concorrência. Nenhum módulo foi assinado, instalado ou carregado nesta revisão.

[Resumo](../validation/qrtr-mhi-source-link-report.json) · [Provedores](../validation/qrtr-mhi-source-link-sources.json) · [Seções](../validation/qrtr-mhi-source-link-runtime.json) · [CRCs](../validation/qrtr-mhi-source-link-versions.json) · [Emulação](../validation/qrtr-mhi-source-link-emulation.json) · [Repetição](../validation/qrtr-mhi-source-link-reproducibility.json).

### Reprodução

Prepare o MHI e o QRTR conforme as [instruções MHI](mhi-host-source-review.md) e a [revisão QRTR](qrtr-stock-trace-review.md). Use Python com pyelftools e Unicorn, Clang Android r536225 e uma saída nova.

~~~sh
export KERNEL_SOURCE KERNEL_OUT STOCK_DIR TEST_PYTHON
export MHI_KO="$MHI_DIR/module/host/mhi.ko"
export MHI_REPORT="$MHI_DIR/evidence/report.json"
export QRTR_KO="$QRTR_DIR/qrtr.ko"
export QRTR_REPORT="$PWD/validation/qrtr-stock-trace-offline-review.json"
export OUT="$WORK/qrtr-mhi"
bash tools/build_qrtr_mhi_source_link.sh
~~~

O [manifesto do kernel](../references/nx809j-qrtr-mhi/source-link-kernel.json) registra as fontes dos 17 CRCs. O [manifesto local](../references/nx809j-qrtr-mhi/source-link-local.json) fixa os arquivos usados. A aceitação pelo kernel e o transporte físico permanecem sem teste nesta revisão.

## English

QRTR MHI was rebuilt with source-built providers. All 9 functions, 9 KCFI prefixes, 25 import CRCs and compared runtime sections and relocations matched. Two independent builds produced the same SHA-256. The CRCs came from 17 kernel, five MHI and three QRTR exports.

Thirteen emulated scenarios matched. The QRTR provider is the stock-trace diagnostic and is unsafe to unload. The original QRTR MHI retry path can miss a concurrent completion. The emulation did not test that race. No module was signed, installed or loaded in this review. Kernel acceptance and physical transport remain untested in this review.
