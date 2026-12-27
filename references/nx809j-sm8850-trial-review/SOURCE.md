# Revisão CNSS prealloc / CNSS prealloc review

A versão OnePlus SM8850 compilou e coincidiu em 8/9 funções. `cnss_initialize_prealloc_pool` divergiu na geração de código em torno da criação do cache. Os CRCs e exportações coincidiram. A comparação normalizada falhou. A causa exata da diferença permanece em investigação. / The OnePlus SM8850 version built and matched 8/9 functions. `cnss_initialize_prealloc_pool` differed in code generation around cache creation. CRCs and exports matched. Normalized comparison failed. The exact cause remains under investigation.

| Arquivo / File | Origem / Origin | Revisão / Revision | Licença / License | SHA-256 |
|---|---|---|---|---|
| `cnss_prealloc/cnss_prealloc.c` | [OnePlus](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/blob/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/wlan/platform/cnss_prealloc/cnss_prealloc.c) | `4c03af1d6d462b9573a7a9f85b983c6bae49497a` | GPL-2.0-only | `2eb511a937b8c429b6d9de834e9aa1e2e13d8271cca18d62784673e99fe1fffc` |
| `cnss_utils/cnss_common.h` | [OnePlus](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/blob/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/wlan/platform/cnss_utils/cnss_common.h) | `4c03af1d6d462b9573a7a9f85b983c6bae49497a` | GPL-2.0-only | `bad976775f9bdcd3d0463156e0e85b7468bfb76d9e31e7ae762f09ab367e6e19` |
| `inc/cnss_prealloc.h` | [OnePlus](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/blob/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/wlan/platform/inc/cnss_prealloc.h) | `4c03af1d6d462b9573a7a9f85b983c6bae49497a` | GPL-2.0-only | `94b12dd58a45e132bae9d9cdf265a77255a23442fbef5d0aff7ca120f7e3ba34` |

As fontes SM8650 e SM8750 também foram avaliadas. A SM8650 precisou desabilitar o caminho de rastreamento de pilha para compilar com os provedores disponíveis e obteve 4/10 funções. A SM8750 usava código de rastreamento com símbolo indisponível. / SM8650 and SM8750 were also evaluated. SM8650 needed stack-trace paths disabled to build with the available providers and matched 4/10 functions. SM8750 used an unavailable stack-trace symbol.

[Resultados estruturados / Structured results](results.json). Nenhuma versão foi instalada. / No version was installed.

## Atualização / Update

O ensaio histórico de CNSS foi resolvido com Android Clang 12833971. Consulte a [auditoria posterior](../../docs/cnss-prealloc-reconstruction.md). / The historical CNSS discrepancy was resolved with Android Clang 12833971. See the later audit.
