# ZRAM · reconstrução parcial offline / partial offline reconstruction

## Português

A candidata foi compilada a partir da revisão pública [OnePlus 94d8d14d](../references/nx809j-zram-source-probe/sources.json), com a integração QPaCE e writeback presentes no original. O [patch](../references/nx809j-zram-source-probe/port.patch) adapta a inclusão do cabeçalho QPaCE e a abertura do dispositivo de apoio à API 6.12. A verificação de tamanho zero segue o código do kernel 6.12. Os caminhos e hashes das fontes estão no manifesto.

Os 127 CRCs de importação coincidem. Foram gerados 109 pelo kernel e 18 pelos provedores recompilados. O ZSMALLOC passou na comparação estrita. O QPaCE tem 10/10 CRCs de exportação e 10/10 prefixos KCFI coincidentes, com 20/22 funções brutas. Seu runtime permanece parcial.

No ZRAM, 50/58 corpos coincidem diretamente. A comparação que normaliza chamadas internas e verifica chamadas externas coincide em 56/58. `backing_dev_store` e `zram_add` ainda divergem nesse critério. O runtime normalizado completo diverge. O módulo é experimental, não foi assinado nem instalado e não teve teste físico.

## English

The candidate was built from the public [OnePlus 94d8d14d revision](../references/nx809j-zram-source-probe/sources.json), with QPaCE and writeback integration present in stock. The patch adapts the QPaCE header inclusion and backing-device opening to the 6.12 API. The zero-size check follows the 6.12 kernel source.

All 127 import CRCs match. The kernel generated 109 and rebuilt providers generated 18. ZSMALLOC passed strict comparison. QPaCE has 10/10 matching export CRCs and 10/10 matching KCFI prefixes, with 20/22 raw functions. Its runtime remains partial.

For ZRAM, 50/58 function bodies match directly. Normalizing internal calls and checking external calls gives 56/58 matches. `backing_dev_store` and `zram_add` still differ under this comparison. Full normalized runtime differs. The module is experimental and was not signed, installed or physically tested.

## Evidências / Evidence

- [Fontes / Sources](../references/nx809j-zram-source-probe/sources.json) · [Provedores do kernel / Kernel providers](../references/nx809j-zram-source-probe/kernel-providers.json) · [Revisões / Reviewed sources](../references/nx809j-zram-source-probe/reviewed.json)
- [Resultado / Result](../validation/zram-oneplus-source-probe-candidate.json) · [Funções / Functions](../validation/zram-oneplus-source-probe/functions.json) · [Runtime](../validation/zram-oneplus-source-probe/runtime.json)
- [QPaCE](../validation/zram-oneplus-source-probe/qpace_drv-report.json) · [ZSMALLOC](../validation/zram-oneplus-source-probe/zsmalloc-report.json)

## Reproduzir / Reproduce

Use uma saída Kbuild ARM64 preparada e Android Clang 12833971. O diretório de provedores deve conter os originais `qpace_drv.ko` e `zsmalloc.ko` com os hashes dos respectivos manifestos. / Use prepared ARM64 Kbuild and Android Clang 12833971. The provider directory must contain the pinned original modules for comparison.

~~~sh
python3 tools/build_source_diagnostic.py --module zram \
  --reference nx809j-zram-source-probe --kernel-source /path/kernel-source \
  --kernel-out /path/prepared-kernel-out --stock /path/originals/zram.ko \
  --provider-directory /path/originals --test-python /path/venv/bin/python3 \
  --output /path/new-output
~~~

O diretório de saída deve ser novo. O resultado continua parcial até a validação das diferenças e do provedor QPaCE. / The output directory must be new. The result remains partial pending review of differences and the QPaCE provider.
