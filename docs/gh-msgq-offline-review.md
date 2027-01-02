# gh_msgq · reconstrução e preparação / reconstruction and preparation

## Português

A candidata usa as [fontes fixadas](../references/nx809j-boot-candidates/gh_msgq.json) em [candidates/boot/gh_msgq](../candidates/boot/gh_msgq/). O [registro de origem](../references/nx809j-gh-msgq-source-abi/evidence.json) e o manifesto registram os arquivos usados.

Dois builds com caminhos normalizados produziram o mesmo ELF. Coincidiram 13/13 funções em bytes, 24/24 CRCs de importação, 7/7 de exportação e 12/12 prefixos KCFI identificáveis. O runtime normalizado e os metadados conferiram. O original não expôs identificadores de tipo KCFI comparáveis.

A candidata foi assinada localmente com o [certificado público](../certificates/coding-br-gh-msgq-trial.pem). O [par AVB](../validation/gh-msgq-boot-trial-20270102.json) passou nas verificações locais e preservou `mem_buf`, `mem_buf_msgq` e `mem_buf_dev`. A [linha de base](../validation/gh-msgq-device-baseline-20270102.json) confirmou o original ativo. O [ensaio autorizado](gh-msgq-device-trial.md) confirmou boot, identidade e vínculos após verificar a recuperação.

## English

Two path-normalized builds produced the same ELF. All 13 function bodies, 24 import CRCs, seven export CRCs and 12 identifiable KCFI prefixes matched. Normalized runtime and metadata matched. Stock KCFI type IDs were unavailable.

The candidate was signed locally. The AVB pair passed local checks and preserved the three validated memory modules. The read-only baseline confirmed the stock module is active. The [authorized trial](gh-msgq-device-trial.md) confirmed boot, identity and binding after recovery verification.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/gh-msgq-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/gh-msgq-signed-trial-20270102.json)
- [Preparação](../tools/prepare_gh_msgq_boot_trial.py) · [TWRP](../tools/gh_msgq_boot_trial.sh) · [Sonda / Probe](../tools/probe_gh_msgq_boot_trial.py)

## Reprodução / Reproduction

Prepare o ambiente descrito em [mem_buf_msgq](mem-buf-msgq-offline-review.md). / Use the same prepared ARM64 environment.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-gh-msgq-repro/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh gh_msgq
OUT="$BUILD_B" bash tools/build_boot_candidate.sh gh_msgq
python3 tools/check_gh_msgq_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/gh_msgq.ko"
~~~
