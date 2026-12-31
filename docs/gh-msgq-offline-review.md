# gh_msgq · revisão offline / offline review

## Português

O provedor Gunyah `gh_msgq` foi compilado duas vezes para ARM64. Os 24 CRCs importados vieram de 13 objetos do kernel e coincidem com o original. As sete exportações, os 13 corpos brutos e as 12 marcas KCFI coincidem. O runtime normalizado coincide com o original e entre as compilações.

O primeiro ensaio divergiu nos caminhos de arquivo incorporados pelo compilador. O mapeamento para o caminho original resolveu a diferença. Os [relatórios](../validation/gh-msgq-20261231/) registram a comparação final.

A candidata não foi assinada nem instalada. Comunicação com o hipervisor e interrupções permanecem sem teste físico.

## English

The Gunyah `gh_msgq` provider was built twice for ARM64. All 24 import CRCs were generated from 13 kernel objects and match stock. Seven exports, 13 raw function bodies and 12 KCFI tags match. Normalized runtime matches stock and the second build.

The first build differed in compiler-embedded filenames. Mapping them to the stock source path resolved the difference. The [reports](../validation/gh-msgq-20261231/) retain the final comparison.

The candidate was neither signed nor installed. Hypervisor communication and interrupts remain physically untested.

## Reprodução / Reproduction

Use an isolated kernel build, ARM64 Clang, Python with pyelftools and modprobe. Use a new output directory without spaces or parentheses.

~~~sh
python3 tools/build_kernel_import_crcs.py \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/gh_msgq.ko" \
  --plan references/nx809j-msm-eva-source-abi/gh-msgq-kernel-crc-plan.json \
  --output "$NEW_DIR/gh-msgq-kernel-crcs.json"

python3 tools/build_kernel_only_provider_review.py --provider gh_msgq \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/gh_msgq.ko" --kernel-crcs "$NEW_DIR/gh-msgq-kernel-crcs.symvers" \
  --output "$NEW_DIR/gh-msgq-build-a"

python3 tools/build_kernel_only_provider_review.py --provider gh_msgq \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/gh_msgq.ko" --kernel-crcs "$NEW_DIR/gh-msgq-kernel-crcs.symvers" \
  --output "$NEW_DIR/gh-msgq-build-b"

python3 tools/compare_module_runtime.py \
  --stock "$NEW_DIR/gh-msgq-build-a/module/gh_msgq.ko" \
  --candidate "$NEW_DIR/gh-msgq-build-b/module/gh_msgq.ko" --codetag-lines
~~~
