# msm-mmrm · revisão offline / offline review

## Português

O `msm-mmrm` gerencia recursos de relógio e é uma dependência de `msm-eva`. A candidata ARM64 foi compilada com 42 CRCs gerados de objetos do kernel e dois do objeto `common.o` do código Qualcomm `clk-qcom`. O objeto do relógio foi compilado a partir das [fontes fixadas](../references/nx809j-partial-candidates/clk-qcom.json). Os dois CRCs foram conferidos com as exportações do módulo original.

Os 44 CRCs de importação, sete exportações, 51 corpos brutos e 43 marcas KCFI coincidem. A comparação normalizada do runtime coincidiu com o original e entre duas compilações. Foi necessário mapear o caminho de origem para reproduzir os nomes usados pelas informações de alocação. Os [relatórios](../validation/msm-mmrm-20261231/) incluem a tabela de entradas gerada de fontes.

A revisão do relógio cobre os dois CRCs usados aqui. A equivalência integral do provedor de relógio permanece separada. A candidata MMRM não foi assinada nem instalada. O gerenciamento de recursos no aparelho permanece sem teste físico.

## English

`msm-mmrm` manages clock resources and is an `msm-eva` dependency. The ARM64 candidate was built using 42 CRCs generated from kernel objects and two from the Qualcomm `clk-qcom` source `common.o` object. The object was compiled from the [pinned sources](../references/nx809j-partial-candidates/clk-qcom.json). Its two CRCs were checked against stock module exports.

All 44 import CRCs, seven exports, 51 raw function bodies and 43 KCFI tags match. Normalized runtime matched stock and a second build. A source path mapping reproduced the allocation tag filenames. The [reports](../validation/msm-mmrm-20261231/) include the source-generated input table.

Clock review here covers the two CRCs used by MMRM. Full clock-provider equivalence remains a separate task. The MMRM candidate was neither signed nor installed. Device resource management remains physically untested.

## Reprodução / Reproduction

Use an isolated kernel build with the pinned configuration, ARM64 Clang, Python with pyelftools and modprobe. Use a new output directory without spaces or parentheses.

~~~sh
python3 tools/build_kernel_import_crcs.py \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/msm-mmrm.ko" \
  --plan references/nx809j-msm-eva-source-abi/mmrm-kernel-crc-plan.json \
  --output "$NEW_DIR/mmrm-kernel-crcs.json"

python3 tools/build_mmrm_source_review.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --kernel-crcs "$NEW_DIR/mmrm-kernel-crcs.symvers" \
  --output "$NEW_DIR/mmrm-build-a"

python3 tools/build_mmrm_source_review.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --kernel-crcs "$NEW_DIR/mmrm-kernel-crcs.symvers" \
  --output "$NEW_DIR/mmrm-build-b"

python3 tools/compare_module_runtime.py \
  --stock "$NEW_DIR/mmrm-build-a/module/msm-mmrm.ko" \
  --candidate "$NEW_DIR/mmrm-build-b/module/msm-mmrm.ko" --codetag-lines
~~~
