# gh_rm_drv · revisão offline / offline review

## Português

O [manifesto](../references/nx809j-boot-candidates/gh_rm_drv.json) identifica as fontes, revisões, caminhos e hashes. As fontes de Gunyah e do kernel usadas para gerar CRCs são verificadas pelo processo de compilação. Os provedores `gh_arm_drv`, `gh_dbl` e `gh_msgq` foram recompilados de fonte.

Duas compilações independentes com caminhos normalizados produziram o mesmo ELF. Coincidiram 129/129 funções em bytes, 85/85 CRCs de importação, 67/67 de exportação e 124/124 prefixos KCFI identificáveis. O runtime normalizado, dados nomeados, BSS, classes de exportação e metadados conferiram. O original não expôs identificadores de tipo KCFI comparáveis.

Dos 85 imports, 79 vieram de provedores do kernel compilados e seis de exportações dos provedores de módulo recompilados. A cópia assinada foi verificada localmente. O ensaio físico depende da sequência de provedores e da preparação de um par AVB que preserve os módulos ativos. O [par AVB](../validation/gh-rm-drv-boot-trial-20270102.json) preservou os seis módulos ativos validados. A [base](../validation/gh-rm-drv-device-baseline-20270102.json) confirmou a identidade original e os vínculos. O [ensaio autorizado](gh-rm-drv-device-trial.md) confirmou boot, identidade e vínculos após verificar a recuperação.

## English

Two clean path-normalized builds produced the same ELF. All 129 function bodies, 85 import CRCs, 67 export CRCs and 124 identifiable KCFI prefixes matched. Normalized runtime, named data, BSS, export classes and metadata matched. Stock KCFI type IDs were unavailable.

The 85 imports came from 79 source-built kernel symbols and six module exports from source-built providers. The signed copy passed local checks. A physical trial requires the provider sequence and an AVB pair preserving active modules. The AVB pair preserved six validated modules. The read-only baseline confirmed stock identity and bindings. The [authorized trial](gh-rm-drv-device-trial.md) confirmed boot, identity and binding after recovery verification.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/gh-rm-drv-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/gh-rm-drv-signed-trial-20270102.json) · [Certificado público / Public certificate](../certificates/coding-br-gh-rm-drv-trial.pem)
- [gh_arm_drv](gh-arm-drv-offline-review.md) · [gh_dbl](gh-dbl-offline-review.md) · [gh_msgq](gh-msgq-device-trial.md)

## Reprodução / Reproduction

Use o ambiente descrito em [gh_msgq](gh-msgq-offline-review.md). / Use the prepared ARM64 environment.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-gh-rm-repro/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh gh_rm_drv
OUT="$BUILD_B" bash tools/build_boot_candidate.sh gh_rm_drv
python3 tools/check_gh_rm_drv_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/gh_rm_drv.ko"
~~~

[Preparação](../tools/prepare_gh_rm_drv_boot_trial.py) · [TWRP](../tools/gh_rm_drv_boot_trial.sh) · [Sonda / Probe](../tools/probe_gh_rm_drv_boot_trial.py)
