# coresight-dummy · Callback e ABI / Callback and ABI

## Português

A candidata passou na comparação offline estrita com 9/9 funções em bytes brutos, 9/9 identificadores KCFI, 19 CRCs do kernel e 10 dos provedores CoreSight. As seções normalizadas, relocações, dependências e exportações também coincidem.

A primeira tentativa usou um cabeçalho com um argumento adicional no callback de habilitação. O identificador KCFI divergiu. Um ensaio de compilação com três e quatro argumentos confirmou a origem da diferença. A nova variante usa o [cabeçalho público LineageOS](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/include/linux/coresight.h) já usado na validação do provedor e ajusta a assinatura ao contrato de três argumentos. As verificações KCFI permanecem habilitadas.

O resultado não comprova operação física nem aceitação pelo kernel do aparelho. Nada foi instalado ou carregado.

## English

The candidate passed strict offline comparison with 9/9 raw functions, 9/9 KCFI identifiers, 19 kernel CRCs and 10 provider CRCs. Normalized sections, relocations, dependencies and exports also match.

The first attempt used a header with an extra enable-callback argument. Its KCFI identifier differed. A compilation probe with three and four arguments identified the cause. The new variant uses the [public LineageOS header](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/include/linux/coresight.h) already used for the validated provider and aligns the callback with the three-argument contract. KCFI remains enabled.

Physical operation and acceptance by the device kernel remain unverified. Nothing was installed or loaded.

## Evidências / Evidence

[Fontes e hashes / Sources and hashes](../references/nx809j-coresight-dummy-prefix-source-abi/evidence.json) · [Alteração / Change](../references/nx809j-coresight-dummy-prefix-source-abi/callback-signature.patch) · [Relatório / Report](../validation/coresight-dummy-strict-upgrade-candidate.json) · [KCFI](../validation/coresight-dummy-prefix-kcfi.json) · [Comparações / Comparisons](../validation/strict-provider-upgrades/coresight-dummy/)
