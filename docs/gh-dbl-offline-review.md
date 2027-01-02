# gh_dbl · revisão offline / offline review

## Português

As [fontes fixadas](../references/nx809j-boot-candidates/gh_dbl.json) registram caminhos locais, URLs, revisão e hashes. O código principal usa GPL-2.0-only. A origem principal é OnePlusOSS, revisão `d56830f69fa7cdda22716d65c8a7c89848938cf2`. O arquivo auxiliar de alocação vem da revisão Coding-BR indicada no manifesto.

Duas compilações com caminhos normalizados produziram o mesmo ELF. Coincidiram 15/15 funções em bytes, 19/19 CRCs de importação, 10/10 de exportação e 13/13 prefixos KCFI identificáveis. O runtime normalizado e os metadados conferiram. O original não expôs identificadores de tipo KCFI comparáveis. Os 19 CRCs de importação vieram de provedores compilados do kernel.

Uma cópia foi assinada localmente com o [certificado público](../certificates/coding-br-gh-dbl-trial.pem). O [par AVB](../validation/gh-dbl-boot-trial-20270102.json) preservou os três módulos de memória, `gh_msgq` e `gh_arm_drv`. A [base somente de leitura](../validation/gh-dbl-device-baseline-20270102.json) confirmou o original ativo. O [ensaio autorizado](gh-dbl-device-trial.md) confirmou boot, identidade e vínculos após verificar a recuperação.

## English

Two path-normalized builds produced the same ELF. All 15 function bodies, 19 import CRCs, 10 export CRCs and 13 identifiable KCFI prefixes matched. Normalized runtime and metadata matched. Stock KCFI type IDs were unavailable. The 19 import CRCs came from source-built kernel providers.

A copy was signed locally. The [AVB pair](../validation/gh-dbl-boot-trial-20270102.json) preserved the three memory modules, `gh_msgq` and `gh_arm_drv`. The [read-only baseline](../validation/gh-dbl-device-baseline-20270102.json) confirmed the original active. The [authorized trial](gh-dbl-device-trial.md) confirmed boot, identity and binding after TWRP recovery verification.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/gh-dbl-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/gh-dbl-signed-trial-20270102.json)

## Reprodução / Reproduction

Use o ambiente descrito em [gh_msgq](gh-msgq-offline-review.md). / Use the prepared ARM64 environment.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-gh-arm-repro/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh gh_dbl
OUT="$BUILD_B" bash tools/build_boot_candidate.sh gh_dbl
python3 tools/check_gh_dbl_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/gh_dbl.ko"
~~~

[Preparação](../tools/prepare_gh_dbl_boot_trial.py) · [TWRP](../tools/gh_dbl_boot_trial.sh) · [Sonda / Probe](../tools/probe_gh_dbl_boot_trial.py)
