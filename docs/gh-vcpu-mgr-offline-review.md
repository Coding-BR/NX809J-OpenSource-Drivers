# gh_vcpu_mgr · revisão offline / offline review

## Português

O [manifesto](../references/nx809j-boot-candidates/gh_vcpu_mgr.json) fixa fontes, revisões, URLs e hashes. O provedor `gh_rm_drv` foi compilado de fonte.

Duas compilações com caminhos normalizados produziram o mesmo ELF. Coincidiram 20/20 funções em bytes, 63/63 CRCs de importação, 1/1 de exportação e 20/20 prefixos KCFI identificáveis. O runtime normalizado e os metadados conferiram. O original não expôs identificadores de tipo KCFI comparáveis. Os imports incluem 56 símbolos do kernel e sete do provedor.

Uma cópia assinada passou nas verificações locais. O [par AVB](../validation/gh-vcpu-mgr-boot-trial-20270102.json) preserva os 12 módulos anteriores. A [base](../validation/gh-vcpu-mgr-device-baseline-20270102.json) confirmou o original e os vínculos. O [ensaio autorizado](gh-vcpu-mgr-device-trial.md) confirmou a identidade ativa e os vínculos.

## English

Two clean path-normalized builds produced the same ELF. All 20 function bodies, 63 import CRCs, one export CRC and 20 identifiable KCFI prefixes matched. Normalized runtime and metadata matched. Stock KCFI type IDs were unavailable. Imports include 56 kernel symbols and seven provider exports.

A signed copy passed local checks. The AVB pair preserves the 12 earlier modules. The read-only baseline confirmed stock identity and bindings. The [authorized trial](gh-vcpu-mgr-device-trial.md) confirmed active identity and bindings.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/gh-vcpu-mgr-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/gh-vcpu-mgr-signed-trial-20270102.json) · [Certificado público / Public certificate](../certificates/coding-br-gh-vcpu-mgr-trial.pem)
- [Provedor gh_rm_drv](gh-rm-drv-offline-review.md)

## Reprodução / Reproduction

Use o ambiente descrito em [gh_msgq](gh-msgq-offline-review.md). / Use the prepared ARM64 environment.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-gh-vcpu-repro/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh gh_vcpu_mgr
OUT="$BUILD_B" bash tools/build_boot_candidate.sh gh_vcpu_mgr
python3 tools/check_gh_vcpu_mgr_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/gh_vcpu_mgr.ko"
~~~

[Preparação](../tools/prepare_gh_vcpu_mgr_boot_trial.py) · [TWRP](../tools/gh_vcpu_mgr_boot_trial.sh) · [Sonda / Probe](../tools/probe_gh_vcpu_mgr_boot_trial.py)
