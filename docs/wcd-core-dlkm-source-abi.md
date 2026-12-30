# WCD Core · revisão de fonte / source review

## Português

A candidata do pacote NX809J passou na comparação offline de 53/53 funções em bytes, seções normalizadas, 57/57 CRCs de importação e 27/27 exportações. Foram gerados CRCs de 56 importações do kernel e uma do provedor pinctrl-msm reconstruído. Os prefixos KCFI comparados coincidiram. A cadeia de provedores foi recompilada de fontes.

Nenhum módulo foi assinado ou instalado nesta rodada. A comparação não verifica áudio físico nem comportamento integral em execução. Os ensaios históricos permanecem documentados separadamente.

## English

The NX809J package candidate passed offline comparison of 53/53 raw functions, normalized sections, 57/57 import CRCs and 27/27 exports. Source objects generated 56 kernel import CRCs and the remaining CRC came from the rebuilt pinctrl-msm provider. Compared KCFI prefixes matched. The provider chain was rebuilt from source.

No module was signed or installed in this round. Physical audio and full runtime behavior remain unverified by this comparison. Historical trials are documented separately.

[Source provenance](../references/nx809j-wcd-core-source-manifest.json) · [Build configuration](../references/nx809j-wcd-core-dlkm-source-abi/diagnostic.json) · [Report](../validation/wcd-core-dlkm-source-abi-candidate.json) · [Comparisons](../validation/source-abi/wcd-core-dlkm/)

~~~sh
python3 tools/build_source_diagnostic.py --module wcd_core_dlkm \
  --reference nx809j-wcd-core-dlkm-source-abi --kernel-source /path/kernel-source \
  --kernel-out /path/prepared-kernel-out --stock /path/wcd_core_dlkm.ko \
  --provider-directory /path/stock-modules --test-python /path/venv/bin/python3 \
  --output /path/new-output
~~~

O diretório de provedores deve conter os módulos originais da cadeia. / The provider directory must contain the original modules in the dependency chain.
