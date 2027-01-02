# qcom_tzmem · revisão offline / offline review

## Português

O [manifesto de fontes](../references/nx809j-boot-candidates/qcom_tzmem.json) fixa URLs, revisões, caminhos e hashes.

Duas compilações independentes com caminhos normalizados produziram o mesmo ELF. Coincidiram 9/9 funções em bytes, 26/26 CRCs de importação, 7/7 de exportação e 8/8 prefixos KCFI identificáveis. O runtime normalizado e os metadados conferiram. O original não expôs identificadores de tipo KCFI comparáveis. Os imports vieram do kernel compilado.

Uma cópia assinada passou nas verificações locais. O [par AVB](../validation/qcom-tzmem-boot-trial-20270102.json) preservou os sete módulos ativos validados. A [base](../validation/qcom-tzmem-device-baseline-20270102.json) confirmou o original e o vínculo com `qcom_scm`. O [ensaio autorizado](qcom-tzmem-device-trial.md) confirmou boot, identidade e vínculo após verificar a recuperação.

## English

Two clean path-normalized builds produced the same ELF. All nine function bodies, 26 import CRCs, seven export CRCs and eight identifiable KCFI prefixes matched. Normalized runtime and metadata matched. Stock KCFI type IDs were unavailable. Imports came from source-built kernel providers.

A signed copy passed local checks. The AVB pair preserved seven validated modules. The read-only baseline confirmed stock identity and binding to `qcom_scm`. The [authorized trial](qcom-tzmem-device-trial.md) confirmed boot, identity and binding after recovery verification.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/qcom-tzmem-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/qcom-tzmem-signed-trial-20270102.json) · [Certificado público / Public certificate](../certificates/coding-br-qcom-tzmem-trial.pem)

## Reprodução / Reproduction

Use o ambiente descrito em [gh_msgq](gh-msgq-offline-review.md). / Use the prepared ARM64 environment.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-gunyah-security-repro/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh qcom_tzmem
OUT="$BUILD_B" bash tools/build_boot_candidate.sh qcom_tzmem
python3 tools/check_qcom_tzmem_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/qcom_tzmem.ko"
~~~

[Preparação](../tools/prepare_qcom_tzmem_boot_trial.py) · [TWRP](../tools/qcom_tzmem_boot_trial.sh) · [Sonda / Probe](../tools/probe_qcom_tzmem_boot_trial.py)
