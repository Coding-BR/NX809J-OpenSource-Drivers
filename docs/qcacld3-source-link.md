# QCACLD3 · ligação com fontes / source-linked build

## Português

A candidata experimental do Wi‑Fi compilou offline com os 595 CRCs de importação iguais aos do módulo original. A tabela de ligação distingue os provedores reconstruídos dos usados apenas para diagnóstico. **A reconstrução integral segue pendente.** Nenhum módulo foi assinado, instalado ou carregado nesta rodada.

| Origem dos CRCs | Quantidade |
|---|---:|
| 140 objetos do kernel compilados de fontes verificadas | 429 |
| [CNSS2 auditado](cnss2-source-audit.md) | 66 |
| Seis provedores de módulos com comparação estrita | 26 |
| [cfg80211 recompilado parcialmente](wireless-stack-review.md) | 43 |
| [IPA compilado, no escopo de 28 funções](qcacld3-ipa-source-audit.md) | 28 |
| Objetos de remoteproc e WALT com escopo de três funções | 3 |

Os 26 símbolos vêm de `cnss_prealloc`, `cnss_utils`, `qmi_helpers`, `qcom_iommu_util`, `qcom_va_minidump` e `cnss_nl`. Os 31 restantes usam `ipam` (28), `rproc_qcom_common` (2) e `sched-walt` (1). A comparação cobre as funções usadas nesta ligação. A equivalência integral desses módulos continua pendente.

Na parte usada pelo QCACLD3, o `cfg80211` gerou os 43 CRCs esperados e 43 prefixos KCFI coincidem. O mapeamento dos caminhos de compilação corrigiu duas diferenças de referências de diagnóstico. A configuração `CONFIG_CFG80211_DEFAULT_PS=n` removeu de `wiphy_new_nm` a ativação de economia de energia que não aparece nesse trecho do original. São 42/43 comparações diretas. Para `cfg80211_calculate_bitrate`, a análise adicional conferiu as seis entradas de 64 bits da tabela anônima, os limites de indexação e a ausência de relocações na tabela. Assim, as 43 funções usadas têm correspondência estática no escopo verificado. O comportamento e o consumo no aparelho seguem sem teste. A tabela de CRCs permaneceu idêntica após essas mudanças. Uma compilação em outra pasta repetiu as contagens e os testes sintéticos, com hash de arquivo diferente.

A candidata QCACLD3 manteve o SHA-256 `0753f5cab571e45dffc6eab141ab4b7026aa85220d05905f879f559109d6ae15` nas religações. São 19.008 entradas de função idênticas em bytes entre 19.383 entradas originais. A comparação por nome com relocações diretas encontrou 18.291 correspondências e 925 nomes divergentes ou sem resolução. Os 792 casos sintéticos de máscara de cadeia coincidem. Esses casos não exercitam o rádio ou o firmware.

A [auditoria atualizada](qcacld3-ipa-source-audit.md) registra o IPA completo, os provedores de escopo limitado e a análise dos 925 nomes divergentes ou sem resolução no QCACLD3. Os relatórios de ligação mais antigos abaixo preservam o histórico. Diferenças só devem ser aceitas como melhorias após análise do comportamento e das consequências. A validação física continua pendente e qualquer instalação exige autorização específica e recuperação verificada.

### Evidências e fontes

- [Resumo](../validation/qcacld3-source-link-summary.json) · [Provedores por símbolo](../validation/qcacld3-source-link-providers.json) · [Recompilação independente](../validation/qcacld3-source-link-reproduction.json)
- [Comparação básica](../validation/qcacld3-source-link-baseline.json) · [Relocações](../validation/qcacld3-source-link-relocations.json) · [Máscara de cadeia](../validation/qcacld3-source-link-chain-mask.json)
- [Auditoria cfg80211](../validation/qcacld3-source-link-cfg80211.json) · [Manifesto dos objetos do kernel](../references/nx809j-qcacld3-source-link/kernel-objects.json)
- [Fonte pública QCACLD3 e ajustes](../references/oneplus-sm8850-qcacld3-137c/manifest.json) · [Perfil v10](qcacld3-chain-mask-v10.md)
- [Fonte pública IPA examinada](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/c36883418ca9ecd2c1e6e4a917ee319e3adaa6be/vendor/qcom/opensource/dataipa) · [Cabeçalho USB experimental](https://android.googlesource.com/kernel/msm/+/75d28b6082384d9a589cb72b44953381c734f508/include/linux/ipa_usb.h) · [Cabeçalho RMNET experimental](https://android.googlesource.com/kernel/msm/+/75d28b6082384d9a589cb72b44953381c734f508/include/uapi/linux/msm_rmnet.h) · [Cabeçalho QMP experimental](https://android.googlesource.com/kernel/msm/+/75d28b6082384d9a589cb72b44953381c734f508/include/linux/mailbox/qmp.h)

Os três cabeçalhos experimentais do IPA serviram apenas à investigação e não entraram na candidata QCACLD3. Seus SHA-256 são, respectivamente, `4ff68695e3a7f62c59b80f6d1b02d528f0c4d4cdcd85398a601c606c90be50d1`, `6620ab4108e39f384a521f04345db43d983c213356ba9dfb538c99670bf68311` e `7532fe755f9fcbd8feb4abbfd71a9cb7a919eb4738619843154cabeacf387c8a`.

### Reprodução offline

Use uma árvore ARM64 Kbuild preparada, Clang Android r536225, `modprobe`, Python com pyelftools e os módulos originais locais. Os scripts de [CNSS2](cnss2-source-audit.md) produzem os provedores e a candidata CNSS2. O [procedimento estrito](../tools/build_source_diagnostic.py) produz os três provedores adicionais descritos abaixo. Use diretórios de saída novos.

~~~sh
export TEST_PYTHON=/path/to/python-with-pyelftools
bash tools/fetch_qcacld3_sources.sh "$PREPARED_QCACLD"
bash tools/build_qcacld3_cfg80211_path.sh \
  "$KERNEL_SOURCE" "$KERNEL_OUT" "$CLANG_BIN" "$STOCK_DIR" "$CFG_OUT"

export KERNEL_SOURCE KERNEL_OUT CLANG_BIN STOCK_DIR PREPARED_QCACLD
export CNSS2_KO CNSS2_SUMMARY PROVIDER_BUILDS EXTRA_PROVIDER_BUILDS OUT
export CFG80211_KO="$CFG_OUT/wireless/cfg80211.ko"
bash tools/build_qcacld3_source_link.sh
~~~

`CNSS2_SUMMARY` aponta para o resumo auditado do CNSS2 e `CNSS2_KO` para a candidata correspondente. `PROVIDER_BUILDS` aponta para a pasta `builds` produzida por `build_cnss2_providers.sh`. Em `EXTRA_PROVIDER_BUILDS`, execute o procedimento abaixo para cada par de nome e referência.

~~~sh
export NX809J_PROVIDER_CACHE_SESSION="qcacld3-$(date +%s)-$$"
mkdir -p "$EXTRA_PROVIDER_BUILDS"
for pair in qcom_iommu_util:qcom-iommu-util qcom_va_minidump:qcom-va-minidump cnss_nl:cnss-nl; do
  name=${pair%%:*}
  ref=${pair#*:}
  "$TEST_PYTHON" tools/build_source_diagnostic.py --module "$name" \
    --reference "nx809j-$ref-source-abi" --kernel-source "$KERNEL_SOURCE" \
    --kernel-out "$KERNEL_OUT" --stock "$STOCK_DIR/$name.ko" \
    --test-python "$TEST_PYTHON" --output "$EXTRA_PROVIDER_BUILDS/$name" \
    --provider-directory "$STOCK_DIR"
done
~~~

Defina `TEST_PYTHON` para o interpretador com pyelftools. O script confere os hashes das fontes e os CRCs antes da ligação. Os hashes dos binários podem variar com os caminhos e a versão das ferramentas. O procedimento não acessa o telefone.

## English

The offline Wi‑Fi candidate has 595/595 matching import CRCs. Of those, 521 come from the audited CNSS2, compiled kernel objects and six strictly checked module providers. Another 43 come from a partial cfg80211 build. The remaining 31 come from scoped IPA, rproc and WALT source builds. The [current audit](qcacld3-ipa-source-audit.md) records their limits.

The cfg80211 source-path mapping and disabled default power-save setting increased direct matches to 42 of 43 scoped functions. A bounded six-entry table comparison resolves the remaining bitrate reference. The full cfg80211 module and device behavior remain unverified. QCACLD3 has 925 differing or unresolved function names under the direct-reference comparison. All 792 synthetic chain-mask cases matched. Full equivalence and hardware behavior remain unverified. Nothing was signed, installed or loaded in this round. The Portuguese section contains the sources and reproduction commands.
