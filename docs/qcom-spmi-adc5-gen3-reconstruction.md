# qcom-spmi-adc5-gen3 · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-spmi-adc5-gen3-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com ABI em revisão.** As 26/26 funções, os 56/56 CRCs de importação, os 3/3 CRCs de exportação, as dependências e as seções verificadas coincidem com o módulo original. A assinatura PKCS#7 local Coding-BR foi verificada.

A fonte OnePlus tinha uma entrada `ADC5_GEN4_VPH2_PWR` ausente nos dados do módulo original. O inicializador foi removido. Passaram 8 verificações simuladas das tabelas de canais. A origem dos símbolos de `qcom_ipc_logging` foi inferida e a ABI desse provedor segue em revisão.

A aceitação pelo kernel e o comportamento no hardware seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI under review.** All 26/26 functions, 56/56 import CRCs, 3/3 export CRCs, dependencies and checked sections match the stock module. The local Coding-BR PKCS#7 signature was verified.

The OnePlus source contained an `ADC5_GEN4_VPH2_PWR` entry absent from the stock module's data. The initializer was removed. Eight simulated channel table checks passed. The `qcom_ipc_logging` symbol ownership was inferred and its provider ABI remains under review.

Kernel acceptance and hardware behavior remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-qcom-spmi-adc5-gen3/SOURCE.md) · [Código / Code](../drivers/qcom-spmi-adc5-gen3/) · [Auditoria / Audit](../validation/qcom-spmi-adc5-gen3-candidate.json) · [Funções / Functions](../validation/qcom-spmi-adc5-gen3-functions.json) · [Seções / Sections](../validation/qcom-spmi-adc5-gen3-runtime.json) · [Certificado / Certificate](../certificates/coding-br-qcom-spmi-adc5-gen3.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom-spmi-adc5-gen3.ko PROVIDER_DIR=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_spmi_adc5_gen3.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qcom-spmi-adc5-gen3-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.

## Revisão estrita offline / Strict offline review

A comparação com provedores recompilados passou em 26/26 funções brutas, 49 CRCs do kernel, 7 CRCs de módulos e 3 exportações. As seções e relocações normalizadas e as dependências coincidiram. Esta candidata não foi assinada ou instalada nesta revisão. A operação física permanece sem teste nesta revisão. Os ensaios anteriores permanecem como histórico.

The comparison with rebuilt providers matched raw functions, kernel and module CRCs, exports, normalized sections and relocations, and dependencies. This revision was unsigned and uninstalled. Physical behavior remains untested for this revision. Earlier trials remain historical.

[Relatório / Report](../validation/qcom-spmi-adc5-gen3-strict-upgrade-candidate.json) · [Fontes / Sources](../references/nx809j-qcom-spmi-adc5-gen3-source-abi/evidence.json) · [Comparações / Comparisons](../validation/strict-provider-upgrades/qcom-spmi-adc5-gen3/)
