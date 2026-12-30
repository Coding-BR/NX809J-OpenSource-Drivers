# ARM SMMU · revisão LineageOS / LineageOS review

A [variante LineageOS](../references/nx809j-arm-smmu-lineage/evidence.json) usa os arquivos públicos fixados de `arm-smmu.c`, `arm-smmu.h`, `arm-smmu-impl.c` e `qcom-io-pgtable.h`. Os demais arquivos permanecem na base OnePlus já registrada. O Kbuild inclui o objeto NVIDIA, portanto a configuração correspondente foi habilitada na candidata.

O objeto ARM64 foi ligado, mas o modpost falhou por importações ausentes do conjunto original. A comparação do objeto encontrou 135/189 funções brutas coincidentes. A candidata anterior OnePlus tinha 161/184. A variante LineageOS permanece experimental, sem módulo final, assinatura ou instalação.

The linked ARM64 object matched 135/189 raw functions and failed modpost. The earlier OnePlus candidate matched 161/184. The LineageOS variant remains experimental and has no completed module or device test.

[Relatório](../validation/arm-smmu-lineage-partial.json) · [Funções](../validation/arm-smmu-lineage-partial/functions.json) · [Configuração](../references/nx809j-arm-smmu-lineage/diagnostic.json)
