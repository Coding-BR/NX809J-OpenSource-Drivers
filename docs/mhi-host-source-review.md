# MHI host · comparação com o original / Stock comparison

## Português

A fonte pública do OnePlus SM8850 reproduziu as 215 funções do `mhi.ko` do NX809J, incluindo seus bytes e as chamadas externas comparadas. Coincidiram os 201 prefixos KCFI, os 134 CRCs de importação, os 63 CRCs de exportação e os campos de nome, licença, vermagic e dependências. As seções e relocações de execução comparadas também coincidiram após normalização de ordem. Foram comparados 26 registros de salto e 25 de instruções alternativas com seus campos e destinos preservados.

Os CRCs de importação vieram de 129 exportações de objetos do kernel, duas de PCIe e três de IPC. As cinco funções dos provedores coincidiram em bytes, prefixos KCFI e CRCs. Os [arquivos de origem](../references/nx809j-mhi-host-review/sources.json) e o [manifesto do kernel](../references/nx809j-mhi-host-review/kernel-sources.json) fixam revisões, URLs e hashes. O [patch de inclusão](../references/nx809j-mhi-host-review/trace-include.patch) faz a compilação reler o cabeçalho de rastreamento local, evitando a inclusão acidental do cabeçalho do kernel preparado.

[Resumo](../validation/mhi-host-source-review-report.json) · [Provedores](../validation/mhi-host-source-review-sources.json) · [Seções](../validation/mhi-host-source-review-runtime.json) · [CRCs](../validation/mhi-host-source-review-versions.json) · [Repetição](../validation/mhi-host-source-review-reproducibility.json).

A comparação é estática. Os arquivos ELF completos contêm metadados de compilação diferentes do original. O módulo não foi assinado, instalado ou carregado nesta revisão. A aceitação pelo kernel do aparelho, a comunicação com o hardware e a operação do Wi-Fi continuam sem teste nesta revisão. O MHI é uma camada compartilhada por vários dispositivos.

### Reprodução

Prepare Clang Android r536225, a árvore e saída Kbuild ARM64 do kernel, os módulos originais locais e Python com pyelftools. O [procedimento de IPC](qrtr-stock-trace-review.md) fornece o módulo e relatório IPC usados na ligação. Use uma saída nova.

~~~sh
export KERNEL_SOURCE KERNEL_OUT STOCK_DIR TEST_PYTHON
export IPC_KO="$IPC_DIR/module/qcom_ipc_logging.ko"
export IPC_REPORT="$IPC_DIR/report.json"
export OUT="$WORK/mhi-host"
bash tools/build_mhi_host_source_link.sh
~~~

A construção verifica os hashes, compila os objetos dos provedores e confere os CRCs antes da ligação. A comparação de alternativas preserva os campos e os destinos das instruções. A comparação de saltos preserva os campos e os destinos de cada registro.

## English

The public OnePlus SM8850 source reproduced all 215 NX809J `mhi.ko` functions, including their bytes and compared external calls. All 201 KCFI prefixes, 134 import CRCs, 63 export CRCs and name, license, vermagic and dependency fields matched. Compared runtime sections and relocations matched after order normalization. The comparison preserved fields and targets for 26 jump records and 25 alternative-instruction records.

Import CRCs came from 129 kernel exports, two PCIe exports and three IPC exports. All five provider functions matched in bytes, KCFI prefixes and CRCs. Source revisions, URLs and hashes are recorded in the manifests above. The include patch ensures the build re-reads the local tracing header.

This is a static comparison. Complete ELF files contain different build metadata. No module was signed, installed or loaded in this review. Device kernel acceptance, hardware communication and Wi-Fi operation remain untested in this review. MHI is shared by several devices. The evidence and reproduction commands are above.
