# qcom_tzmem · revisão offline / offline review

## Português

O [manifesto de fontes](../references/nx809j-boot-candidates/qcom_tzmem.json) fixa URLs, revisões, caminhos e hashes.

Duas compilações independentes com caminhos normalizados produziram o mesmo ELF. Coincidiram 9/9 funções em bytes, 26/26 CRCs de importação, 7/7 de exportação e 8/8 prefixos KCFI identificáveis. O runtime normalizado e os metadados conferiram. O original não expôs identificadores de tipo KCFI comparáveis. Os imports vieram do kernel compilado.

Uma cópia assinada passou nas verificações locais. A candidata não foi gravada no aparelho. O teste exige autorização específica e preservação dos módulos já validados.

## English

Two clean path-normalized builds produced the same ELF. All nine function bodies, 26 import CRCs, seven export CRCs and eight identifiable KCFI prefixes matched. Normalized runtime and metadata matched. Stock KCFI type IDs were unavailable. Imports came from source-built kernel providers.

A signed copy passed local checks. The candidate has not been installed. A device trial requires specific authorization and preservation of previously validated modules.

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
