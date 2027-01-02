# llcc-qcom · revisão offline / offline review

## Português

A candidata de `llcc-qcom` foi compilada duas vezes para ARM64 usando o código existente em [drivers/llcc-qcom](../drivers/llcc-qcom/) e o Kbuild fixado no [plano dos provedores](../references/nx809j-msm-eva-source-abi/provider-plan.json).

Os 27 CRCs de importação foram gerados de 18 objetos do kernel e coincidem com o original. As oito exportações e os 17 corpos brutos de função coincidem. As 14 marcas KCFI compartilhadas também coincidem. O comparador de runtime encontrou correspondência normalizada entre o original e a candidata e entre as duas compilações. Os [relatórios](../validation/llcc-qcom-20261231/) registram os resultados.

**Estado offline.** A candidata não foi assinada nem instalada. O comportamento do controlador de cache, a inicialização de hardware e a retomada não foram testados. O resultado não comprova funcionamento físico.

## English

The `llcc-qcom` candidate was built twice for ARM64 using the existing [source](../drivers/llcc-qcom/) and the pinned Kbuild in the [provider plan](../references/nx809j-msm-eva-source-abi/provider-plan.json).

All 27 import CRCs were generated from 18 kernel objects and match stock. Eight exports and 17 raw function bodies match. All 14 shared KCFI tags match. Normalized runtime comparison matches stock and also matches between the two builds. The [reports](../validation/llcc-qcom-20261231/) retain the results.

**Offline status.** The candidate was neither signed nor installed. Cache-controller behavior, hardware initialization and resume remain untested.

## Reprodução / Reproduction

Use an isolated kernel build with the pinned configuration, ARM64 Clang, Python with pyelftools and modprobe. The output directory must be new and have no spaces or parentheses.

~~~sh
python3 tools/build_kernel_import_crcs.py \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/llcc-qcom.ko" \
  --plan references/nx809j-msm-eva-source-abi/llcc-kernel-crc-plan.json \
  --output "$NEW_DIR/llcc-kernel-crcs.json"

python3 tools/build_llcc_source_review.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/llcc-qcom.ko" --kernel-crcs "$NEW_DIR/llcc-kernel-crcs.symvers" \
  --output "$NEW_DIR/llcc-build-a"

python3 tools/build_llcc_source_review.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/llcc-qcom.ko" --kernel-crcs "$NEW_DIR/llcc-kernel-crcs.symvers" \
  --output "$NEW_DIR/llcc-build-b"

python3 tools/compare_module_runtime.py \
  --stock "$NEW_DIR/llcc-build-a/module/llcc-qcom.ko" \
  --candidate "$NEW_DIR/llcc-build-b/module/llcc-qcom.ko" --codetag-lines
~~~

## Atualização de 02/01/2027 / Update

A [candidata assinada](llcc-qcom-device-trial.md) iniciou com o Build ID esperado e o controlador vinculado. Cinco dependentes estavam ativos. Os testes físicos de cache e retomada permanecem pendentes. / The signed candidate booted and bound to the controller with five active consumers. Physical cache and resume testing remain pending.
