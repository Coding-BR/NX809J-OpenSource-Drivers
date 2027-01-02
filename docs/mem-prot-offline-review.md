# mem-prot · revisão offline / offline review

## Português

O [manifesto](../references/nx809j-boot-candidates/mem-prot.json) fixa fontes, URLs, revisões e hashes. O provedor `qcom-scm` foi compilado de fonte.

Duas compilações com caminhos normalizados produziram o mesmo ELF. Coincidiram 8/8 funções em bytes, 38/38 CRCs de importação, 2/2 de exportação e 8/8 prefixos KCFI identificáveis. O runtime normalizado e os metadados conferiram. O original não expôs identificadores de tipo KCFI comparáveis. Os imports incluem 37 símbolos do kernel e um do provedor.

Uma cópia assinada passou nas verificações locais. O [par AVB](../validation/mem-prot-boot-trial-20270102.json) preservou nove módulos ativos validados. A [base](../validation/mem-prot-device-baseline-20270102.json) confirmou o original e seus vínculos. O [ensaio autorizado](mem-prot-device-trial.md) confirmou boot, identidade e vínculos após verificar a recuperação.

## English

Two clean path-normalized builds produced the same ELF. All eight function bodies, 38 import CRCs, two export CRCs and eight identifiable KCFI prefixes matched. Normalized runtime and metadata matched. Stock KCFI type IDs were unavailable. Imports include 37 kernel symbols and one source-built module export.

A signed copy passed local checks. The AVB pair preserved nine validated modules. The read-only baseline confirmed stock identity and bindings. The [authorized trial](mem-prot-device-trial.md) confirmed boot, identity and binding after recovery verification.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/mem-prot-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/mem-prot-signed-trial-20270102.json) · [Certificado público / Public certificate](../certificates/coding-br-mem-prot-trial.pem)
- [qcom-scm](qcom-scm-offline-review.md)

## Reprodução / Reproduction

Use o ambiente descrito em [gh_msgq](gh-msgq-offline-review.md). / Use the prepared ARM64 environment.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-gunyah-security-repro/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh mem-prot
OUT="$BUILD_B" bash tools/build_boot_candidate.sh mem-prot
python3 tools/check_mem_prot_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/mem-prot.ko"
~~~

[Preparação](../tools/prepare_mem_prot_boot_trial.py) · [TWRP](../tools/mem_prot_boot_trial.sh) · [Sonda / Probe](../tools/probe_mem_prot_boot_trial.py)
