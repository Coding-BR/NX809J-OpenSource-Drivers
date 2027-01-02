# mem_buf_msgq · reconstrução e preparação / reconstruction and preparation

## Português

A candidata usa as fontes de [OnePlus SM8850 na revisão fixada](../references/nx809j-boot-candidates/mem_buf_msgq.json), com os arquivos em [candidates/boot/mem_buf_msgq](../candidates/boot/mem_buf_msgq/). O [registro de origem](../references/nx809j-mem-buf-msgq-source-abi/evidence.json) contém licença, revisão e hashes.

Três builds com caminhos normalizados produziram o mesmo ELF. Coincidiram 12/12 funções em bytes, 42/42 CRCs de importação, 11/11 de exportação e 12/12 prefixos KCFI. O runtime normalizado, as classes de exportação e os metadados conferiram. O original não expôs identificadores de tipo KCFI para comparação. Os 42 imports incluem 34 símbolos do kernel compilado e oito dos provedores `mem_buf_dev` e `gh_msgq` compilados. A operação desses provedores em hardware não foi demonstrada pelos builds.

A candidata foi assinada localmente com o [certificado público Coding-BR](../certificates/coding-br-mem-buf-msgq-trial.pem). O [par AVB](../validation/mem-buf-msgq-boot-trial-20270102.json) passou na verificação local e preservou o `mem_buf` já validado. A [coleta de base](../validation/mem-buf-msgq-device-baseline-20270102.json) confirmou que `mem_buf_msgq` original continua ativo. Nenhuma gravação deste candidato foi feita. O teste físico requer autorização específica para `vendor_boot_a` e `vbmeta_a`, conferência do TWRP e da recuperação.

## English

The candidate uses the pinned OnePlus SM8850 sources linked above. The source record includes licenses, revisions and hashes. Three path-normalized builds produced the same ELF. All 12 function bodies, 42 import CRCs, 11 export CRCs and 12 KCFI prefixes matched. Normalized runtime, export classes and metadata matched. Stock KCFI type IDs were unavailable. Imports include 34 compiled kernel symbols and eight from source-built `mem_buf_dev` and `gh_msgq` providers. Builds do not prove provider hardware operation.

The candidate was signed locally. The AVB pair passed local checks and preserved the previously validated `mem_buf`. The read-only baseline confirmed stock `mem_buf_msgq` is still active. No candidate write occurred. Physical testing requires specific authorization, TWRP access and verified recovery.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/mem-buf-msgq-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/mem-buf-msgq-signed-trial-20270102.json)
- [Par AVB / AVB pair](../validation/mem-buf-msgq-boot-trial-20270102.json)
- [Preparação](../tools/prepare_mem_buf_msgq_boot_trial.py) · [TWRP](../tools/mem_buf_msgq_boot_trial.sh) · [Sonda / Probe](../tools/probe_mem_buf_msgq_boot_trial.py)

## Reprodução / Reproduction

Use um kernel ARM64 preparado com Clang Android r536225 e `CONFIG_LOCALVERSION="-maybe-dirty-4k"`. Configure `KERNEL_SOURCE`, `KERNEL_OUT`, `VENDOR_BOOT`, `VENDOR_DLK` e `TEST_PYTHON`. Use o inventário original verificado para as duas pastas de módulos. / Prepare the kernel and verified stock directories, then use new output paths without spaces.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-mem-buf-msgq/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh mem_buf_msgq
OUT="$BUILD_B" bash tools/build_boot_candidate.sh mem_buf_msgq
python3 tools/check_mem_buf_msgq_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/mem_buf_msgq.ko"
~~~
