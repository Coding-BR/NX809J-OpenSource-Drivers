# qcom_tsens · variante térmica em análise

O cabeçalho OnePlus SM8850 chama `set_trips` ao desabilitar o modo. O
[auxiliar público SM8650](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8650/blob/e39bf7032e38c547d588372a11a5dd55eb714860/drivers/thermal/qcom/thermal_zone_internal.h)
não faz essa chamada. A desmontagem da função original
`qti_tz_change_mode` do módulo local, SHA-256
`55cda63b0c8a3ef60b5042efa1b0d642760d8cdad750e258a01994a5cf075117`,
também não mostra chamada indireta nesse trecho.

A comparação experimental remove apenas essa chamada da fonte SM8850,
preservando a estrutura de iteração por trips exigida pelos cabeçalhos locais
6.12. A substituição exata consta no diagnóstico ABI. A variante SM8650 usa
uma lista de instâncias diferente e não foi copiada integralmente. Não houve
teste no aparelho. A equivalência térmica permanece sem validação física.

The experimental comparison uses the public SM8650 behavior and the local stock
function as evidence for this one change. No physical thermal validation or
installation has occurred. The strict comparison remains unchanged.

[Hash da fonte consultada](nx809j-tsens-i2c-reviewed-sources.json) ·
[Configuração](nx809j-qcom-tsens-source-abi/diagnostic.json)
