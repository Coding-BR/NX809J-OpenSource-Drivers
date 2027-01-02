# qcom-scm · revisão offline / offline review

## Português

O [manifesto de fontes](../references/nx809j-boot-candidates/qcom-scm.json) fixa URLs, revisões, caminhos e hashes. Os provedores `gh_rm_drv` e `qcom_tzmem` foram compilados de fonte.

Duas compilações independentes com caminhos normalizados produziram o mesmo ELF. Coincidiram 132/132 funções em bytes, 93/93 CRCs de importação, 98/98 de exportação e 124/124 prefixos KCFI identificáveis. O runtime normalizado e os metadados conferiram. O original não expôs identificadores de tipo KCFI comparáveis. Os imports incluem 86 símbolos do kernel e sete dos provedores de módulo.

Uma cópia assinada passou nas verificações locais. Nenhuma gravação foi feita para esta candidata. O teste exige a sequência dos provedores, autorização específica e recuperação verificada.

## English

Two clean path-normalized builds produced the same ELF. All 132 function bodies, 93 import CRCs, 98 export CRCs and 124 identifiable KCFI prefixes matched. Normalized runtime and metadata matched. Stock KCFI type IDs were unavailable. Imports include 86 kernel symbols and seven source-built module exports.

A signed copy passed local checks. The [AVB pair](../validation/qcom-scm-boot-trial-20270102.json) preserved eight validated modules. The [read-only baseline](../validation/qcom-scm-device-baseline-20270102.json) confirmed stock identity and bindings. The [authorized trial](qcom-scm-device-trial.md) confirmed boot, identity and binding after recovery verification.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/qcom-scm-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/qcom-scm-signed-trial-20270102.json) · [Certificado público / Public certificate](../certificates/coding-br-qcom-scm-trial.pem)
- [gh_rm_drv](gh-rm-drv-offline-review.md) · [qcom_tzmem](qcom-tzmem-offline-review.md)

## Reprodução / Reproduction

Use o ambiente descrito em [gh_msgq](gh-msgq-offline-review.md). / Use the prepared ARM64 environment.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-gunyah-security-repro/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh qcom-scm
OUT="$BUILD_B" bash tools/build_boot_candidate.sh qcom-scm
python3 tools/check_qcom_scm_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/qcom-scm.ko"
~~~

[Preparação](../tools/prepare_qcom_scm_boot_trial.py) · [TWRP](../tools/qcom_scm_boot_trial.sh) · [Sonda / Probe](../tools/probe_qcom_scm_boot_trial.py)
