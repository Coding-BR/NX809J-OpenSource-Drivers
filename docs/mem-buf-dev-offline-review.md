# mem_buf_dev · revisão offline / offline review

## Português

A candidata usa as [fontes fixadas](../references/nx809j-boot-candidates/mem_buf_dev.json) em [candidates/boot/mem_buf_dev](../candidates/boot/mem_buf_dev/). O [registro de origem](../references/nx809j-mem-buf-dev-source-abi/evidence.json) reúne revisão, licença e hashes.

Três builds com caminhos normalizados produziram o mesmo ELF. Coincidiram 116/116 funções, 104/104 CRCs de importação, 67/67 de exportação e 104/104 prefixos KCFI. O runtime normalizado incluiu a comparação de objetos de dados nomeados, BSS e etiquetas de alocação com diferenças de linha registradas. O original não expôs identificadores de tipo KCFI comparáveis. Os imports incluem 93 símbolos do kernel e 11 de quatro provedores compilados de fonte. Esses provedores seguem com validação de hardware própria.

Uma cópia assinada Coding-BR foi verificada localmente. O módulo original permanece no aparelho. O [par AVB](../validation/mem-buf-dev-boot-trial-20270102.json) foi preparado e verificado localmente, preservando `mem_buf` e `mem_buf_msgq`. A [linha de base](../validation/mem-buf-dev-device-baseline-20270102.json) confirmou o original ativo e os vínculos. O [ensaio posterior](mem-buf-dev-device-trial.md) confirmou boot, identidade e vínculos.

## English

Three path-normalized builds produced the same ELF. All 116 function bodies, 104 import CRCs, 67 export CRCs and 104 KCFI prefixes matched. Normalized runtime included named data, BSS and allocation tags with source-line differences recorded. Stock KCFI type IDs were unavailable. Imports include 93 kernel symbols and 11 from four source-built providers. Provider hardware validation remains separate.

A locally signed Coding-BR copy passed verification. The stock module was active during preparation. The [AVB pair](../validation/mem-buf-dev-boot-trial-20270102.json) passed local verification and preserved `mem_buf` and `mem_buf_msgq`. The read-only baseline confirmed stock identity and bindings. The [subsequent authorized trial](mem-buf-dev-device-trial.md) confirmed boot, identity and binding.

## Evidências / Evidence

- [Reprodutibilidade / Reproducibility](../validation/mem-buf-dev-reproducibility-20270102.json)
- [Assinatura / Signature](../validation/mem-buf-dev-signed-trial-20270102.json) · [Certificado público / Public certificate](../certificates/coding-br-mem-buf-dev-trial.pem)

## Reprodução / Reproduction

Prepare o ambiente de compilação descrito em [mem_buf_msgq](mem-buf-msgq-offline-review.md). Use novos diretórios de saída. / Use the same prepared ARM64 environment and new output directories.

~~~sh
export BOOT_MANIFEST="$PWD/references/nx809j-mem-buf-dev/boot-stock-manifest.json"
export NORMALIZE_BUILD_PATHS=1
OUT="$BUILD_A" bash tools/build_boot_candidate.sh mem_buf_dev
OUT="$BUILD_B" bash tools/build_boot_candidate.sh mem_buf_dev
python3 tools/check_mem_buf_dev_reproducibility.py \
  --first "$BUILD_A" --second "$BUILD_B" --stock "$VENDOR_BOOT/mem_buf_dev.ko"
~~~

[Preparação](../tools/prepare_mem_buf_dev_boot_trial.py) · [TWRP](../tools/mem_buf_dev_boot_trial.sh) · [Sonda / Probe](../tools/probe_mem_buf_dev_boot_trial.py)
