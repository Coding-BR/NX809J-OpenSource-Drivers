# qcom-dload-mode · reconstrução offline / offline reconstruction

## Português

A [candidata](../drivers/qcom-dload-mode/) parte da [fonte LineageOS fixada](../references/nx809j-qcom-dload-mode/sources.json). A revisão adiciona o registro e a remoção do notificador de reinício, a verificação do log e os comandos de diagnóstico observados no original. Os cabeçalhos e hashes estão no manifesto.

A [ligação offline](../validation/qcom-dload-mode-source-review-candidate.json) reproduziu **36/36 CRCs de importação**. A [procedência](../validation/qcom-dload-mode-source/providers.json) registra 30 do kernel, incluindo `module_layout`, e 6 de quatro provedores compilados de fonte. O [comparador de relocações](../validation/qcom-dload-mode-source/relocation-audit.json) encontrou 15/16 funções coincidentes dentro do escopo analisado. `param_set_download_mode` tem 728 bytes no original e 704 na candidata. O caminho de formato 6 fornece argumentos explícitos para evitar o uso de argumentos variáveis ausentes.

O [runtime completo](../validation/qcom-dload-mode-source/runtime.json) ainda diverge. Nome, licença, alias e vermagic coincidem. As dependências têm os mesmos nomes em ordem diferente. Duas compilações tiveram [runtime normalizado coincidente entre si](../validation/qcom-dload-mode-source/repeat-runtime.json). Os testes em host cobriram caminhos normais e de reinício com funções simuladas. Os provedores têm limitações próprias.

**Não execute os comandos de falha.** O parâmetro `download_mode` contém comandos de diagnóstico do fabricante que podem provocar falha ou pânico do kernel. Eles não foram executados. A candidata continua parcial e não foi assinada ou instalada.

## English

The [candidate](../drivers/qcom-dload-mode/) uses the pinned LineageOS source and adapts the restart notifier, log gate and vendor diagnostics observed in the stock module. The source manifest records revisions and hashes.

The offline link matched **36/36 import CRCs** from source-built objects and provider modules. The relocation-aware audit matched 15/16 functions. The remaining parameter handler differs in size. Its format-6 path explicitly supplies the missing variadic arguments. Whole-module runtime still differs. Dependency names match in a different order. Two independent builds matched each other under runtime normalization.

**Do not invoke the crash diagnostics.** The vendor parameter includes commands that can fault or panic the kernel. They were not executed. Host tests used stubs for normal and restart paths. No module was signed or installed.

## Reproduzir / Reproduce

Use a prepared ARM64 kernel output, the pinned compiler, Python with pyelftools, and the source-built SCM and minidump modules whose hashes match the linked [SCM report](../validation/qcom-scm-source-abi-candidate.json) and [minidump report](../validation/minidump-source-abi-candidate.json). The output must be a new path without spaces or parentheses.

~~~sh
python3 tools/build_qcom_dload_review.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$STOCK_DIR/qcom-dload-mode.ko" \
  --scm-module "$SCM_MODULE" --minidump-module "$MINIDUMP_MODULE" \
  --output "$NEW_DIR"
~~~

O modpost dos provedores locais usa avisos para imports transitivos não ligados. Os CRCs diretos são conferidos com as exportações geradas dos objetos. O Kbuild avisa sobre a ausência do `Module.symvers` global e recebe a tabela restrita de provedores explicitamente. / The local provider modpost step warns about unresolved transitive imports. Direct CRCs are checked against generated object exports. Kbuild receives the restricted provider table explicitly.
