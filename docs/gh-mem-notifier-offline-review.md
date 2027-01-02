# gh_mem_notifier · revisão offline / offline review

## Português

O [manifesto de fontes](../references/nx809j-boot-candidates/gh_mem_notifier.json) fixa URLs, revisões, caminhos e hashes. A candidata usa o provedor `gh_rm_drv` compilado de fonte.

Duas compilações independentes com caminhos normalizados produziram o mesmo ELF. Coincidiram 5/5 funções em bytes, 6/6 CRCs de importação, 2/2 de exportação e 5/5 prefixos KCFI identificáveis. O runtime normalizado e os metadados conferiram. O original não expôs identificadores de tipo KCFI comparáveis. Quatro imports vieram do kernel e dois do provedor recompilado.

A cópia assinada passou nas verificações locais. O [par AVB](../validation/gh-mem-notifier-boot-trial-20270102.json) preservou onze módulos validados. A [base](../validation/gh-mem-notifier-device-baseline-20270102.json) confirmou o original e os vínculos. O [ensaio autorizado](gh-mem-notifier-device-trial.md) confirmou a identidade ativa e os vínculos.

## English

Two clean path-normalized builds produced the same ELF. All five function bodies, six import CRCs, two export CRCs and five identifiable KCFI prefixes matched. Normalized runtime and metadata matched. Stock KCFI type IDs were unavailable. Four imports came from the kernel and two from the source-built provider.

The signed copy passed local checks. The AVB pair preserved eleven validated modules. The read-only baseline confirmed stock identity and bindings. The [authorized trial](gh-mem-notifier-device-trial.md) confirmed active identity and bindings.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/gh-mem-notifier-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/gh-mem-notifier-signed-trial-20270102.json) · [Certificado público / Public certificate](../certificates/coding-br-gh-mem-notifier-trial.pem)
- [Provedor gh_rm_drv](gh-rm-drv-offline-review.md)

## Reprodução / Reproduction

Use o ambiente descrito em [gh_msgq](gh-msgq-offline-review.md). / Use the prepared ARM64 environment.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-gh-mem-notifier-repro/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh gh_mem_notifier
OUT="$BUILD_B" bash tools/build_boot_candidate.sh gh_mem_notifier
python3 tools/check_gh_mem_notifier_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/gh_mem_notifier.ko"
~~~

[Preparação](../tools/prepare_gh_mem_notifier_boot_trial.py) · [TWRP](../tools/gh_mem_notifier_boot_trial.sh) · [Sonda / Probe](../tools/probe_gh_mem_notifier_boot_trial.py)
