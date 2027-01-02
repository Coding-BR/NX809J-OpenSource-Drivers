# gh_rm_heap_manager · revisão offline / offline review

## Português

O [manifesto](../references/nx809j-boot-candidates/gh_rm_heap_manager.json) fixa fontes, URLs, revisões e hashes. Os provedores `gh_rm_drv` e `mem-prot` foram compilados de fonte.

Duas compilações com caminhos normalizados produziram o mesmo ELF. Coincidiram 8/8 funções em bytes, 19/19 CRCs de importação, 4/4 de exportação e 5/5 prefixos KCFI identificáveis. O runtime normalizado e os metadados conferiram. O original não expôs identificadores de tipo KCFI comparáveis. Os imports incluem 11 símbolos do kernel e oito dos provedores de módulo.

Uma cópia assinada passou nas verificações locais. A candidata não foi gravada. O teste depende da sequência dos provedores e de autorização específica.

## English

Two clean path-normalized builds produced the same ELF. All eight function bodies, 19 import CRCs, four export CRCs and five identifiable KCFI prefixes matched. Normalized runtime and metadata matched. Stock KCFI type IDs were unavailable. Imports include 11 kernel symbols and eight source-built module exports.

A signed copy passed local checks. The candidate has not been installed. Testing requires the provider sequence and specific authorization.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/gh-rm-heap-manager-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/gh-rm-heap-manager-signed-trial-20270102.json) · [Certificado público / Public certificate](../certificates/coding-br-gh-rm-heap-manager-trial.pem)
- [gh_rm_drv](gh-rm-drv-device-trial.md) · [mem-prot](mem-prot-offline-review.md)

## Reprodução / Reproduction

Use o ambiente descrito em [gh_msgq](gh-msgq-offline-review.md). / Use the prepared ARM64 environment.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-gunyah-security-repro/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh gh_rm_heap_manager
OUT="$BUILD_B" bash tools/build_boot_candidate.sh gh_rm_heap_manager
python3 tools/check_gh_rm_heap_manager_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/gh_rm_heap_manager.ko"
~~~
