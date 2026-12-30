# Display Helper · revisão offline / offline review

O `drm_display_helper` reúne auxiliares do DisplayPort e DSC. A [candidata mista](../references/nx809j-drm-display-helper-mixed/adaptation.md) foi compilada para ARM64 com o Clang Android 12833971. A seleção de fontes e as adaptações estão descritas nas [evidências](../references/nx809j-drm-display-helper-mixed/evidence.json).

O [relatório](../validation/drm-display-helper-mixed-partial.json) registra 198/219 funções brutas coincidentes, 160/160 CRCs de exportação, 89/89 CRCs de importação e 159/159 identificadores KCFI. O runtime normalizado diverge. As 21 funções divergentes estão listadas no relatório. O teste local do GUID passou em 512 verificações simuladas. A candidata permanece parcial, sem assinatura ou instalação.

A tentativa com a base mais recente exigia importações adicionais. Uma variante com a mesma base e geração de GUID local manteve duas exportações extras. A versão mista usa fontes anteriores para aproximar a interface exportada. As fontes históricas precisam de revisão das correções posteriores antes de uso.

The mixed ARM64 candidate matches 198/219 raw functions, all 160 export CRCs, all 89 import CRCs and 159 KCFI identifiers. Normalized runtime differs. The host GUID test passed 512 simulated checks. The candidate remains partial, unsigned and uninstalled.

## Reproduzir / Reproduce

Use the [Android compiler](android-clang-r536225.md), the local kernel source and the original module. The strict diagnostic is expected to reject the remaining differences.

```bash
python3 tools/test_drm_display_guid_candidate.py
python3 tools/build_source_diagnostic.py --module drm_display_helper \
  --reference nx809j-drm-display-helper-mixed \
  --kernel-source /caminho/kernel-source --kernel-out /caminho/kernel-out \
  --stock /caminho/drm_display_helper.ko --test-python /caminho/python \
  --output /caminho/saida-nova
```
