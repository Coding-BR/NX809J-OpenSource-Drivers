# SPCOM · revisão de fonte / source review

## Português

A candidata Qualcomm fixada passou na comparação offline de 31/31 funções, seções normalizadas, dependências e 73/73 CRCs de importação. A compilação gerou 70 CRCs de objetos do kernel e três do provedor qcom_ipc_logging reconstruído. A cadeia de 19 módulos passou na comparação de fonte. O objeto agregado `kernel/sched/build_utility.c` inclui `completion.c`, conforme o Kbuild do kernel.

A adaptação existente está documentada na origem. Nenhuma assinatura, instalação ou validação de comunicação com o hardware foi feita nesta rodada.

## English

The pinned Qualcomm candidate passed offline comparison of 31/31 functions, normalized sections, dependencies and 73/73 import CRCs. The build generated 70 CRCs from kernel objects and three from the rebuilt qcom_ipc_logging provider. The 19-module dependency chain passed source comparison. The kernel Kbuild includes `completion.c` in the `kernel/sched/build_utility.c` translation unit.

The existing adaptation is documented with the source. No signing, installation or hardware communication validation occurred in this round.

[Source and adaptation](../references/nx809j-spcom-qualcomm/SOURCE.md) · [Build configuration](../references/nx809j-spcom-source-abi/diagnostic.json) · [Report](../validation/spcom-source-abi-candidate.json) · [Comparisons](../validation/source-abi/spcom/)

~~~sh
python3 tools/build_source_abi_batch.py --jobs 3 \
  --kernel-source /path/kernel-source --kernel-out /path/prepared-kernel-out \
  --stock-directory /path/stock-modules --test-python /path/venv/bin/python3 \
  --cache /path/new-cache spcom
~~~

O diretório deve conter os módulos originais da cadeia. / The directory must contain the original modules in the dependency chain.
