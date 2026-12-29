# qcom_spss · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-spss-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com ABI em revisão.** O módulo coincidiu em 23/23 símbolos de função, 74/74 CRCs de importação, 2/2 exportações e nas seções e relocações verificadas. As dependências coincidem e a assinatura PKCS#7 local Coding-BR foi verificada.

Passaram 6 verificações simuladas de leitura de tamanho da imagem SPSS. A função original armazena o endereço do registrador em 32 bits, com truncamento observado na simulação para endereços acima de 4 GiB. A atribuição dos símbolos QMP, SCM e MDT foi inferida e as ABIs dos provedores seguem em revisão.

O hardware e a aceitação pelo kernel seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI under review.** The module matched 23/23 function symbols, 74/74 import CRCs, 2/2 exports and the checked sections and relocations. Dependencies match and the local Coding-BR PKCS#7 signature was verified.

6 simulated SPSS image-size read checks passed. The original function stores the register address in 32 bits, with truncation observed in simulation for addresses above 4 GiB. QMP, SCM and MDT symbol ownership was inferred and the provider ABIs remain under review.

Hardware and kernel acceptance remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-qcom-spss/SOURCE.md) · [Código / Code](../drivers/qcom-spss/) · [Auditoria / Audit](../validation/qcom-spss-candidate.json) · [Funções / Functions](../validation/qcom-spss-functions.json) · [Seções / Sections](../validation/qcom-spss-runtime.json) · [Certificado / Certificate](../certificates/coding-br-qcom-spss.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_spss.ko OUT=/path/new-output PROVIDER_DIR=/path/providers \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_spss.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.

## Provedores compilados / Source-built providers

A revisão adicional compilou fontes de QMP, SCM e MDT. Seis dos sete CRCs conferem com o original. `qmp_get` gerou `0x1e68b427` frente a `0x91c79421` e continua inferido. A candidata recompilada usa os seis CRCs gerados pelas fontes e 41 CRCs de importação calculados no lote de objetos do kernel. Os 74 CRCs de importação, 2 de exportação, 23 símbolos de função e as seções verificadas coincidem. Os seis testes simulados passaram. Os demais CRCs ainda dependem da tabela diagnóstica ou de provedores de módulos originais. A assinatura, o carregamento e o hardware não foram testados nesta revisão. A versão vermagic difere e não houve geração de BTF.

The additional review compiled QMP, SCM and MDT sources. Six of seven CRCs match stock. `qmp_get` generated `0x1e68b427` versus `0x91c79421` and remains inferred. The rebuilt candidate uses the six source-generated CRCs and 41 import CRCs calculated in the kernel object batch. All 74 import CRCs, 2 export CRCs, 23 function symbols and checked sections match. Six simulated tests passed. Other CRCs still rely on the diagnostic table or stock module providers. Signing, loading and hardware were not tested in this review. Vermagic differs and BTF was not generated.

[Comparação de provedores](../validation/qcom-spss-compiled-provider-abis.json) · [Candidata / Candidate](../validation/qcom-spss-compiled-provider-candidate.json) · [Fontes / Sources](../references/nx809j-qcom-spss-provider-review/sources.json) · [Lote / Batch](kernel-provider-batch.md)

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
STOCK=/path/qcom_spss.ko OUT=/path/new-provider-review \
bash tools/review_qcom_spss_providers.sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/new-provider-review/kernel-out \
SYMVERS=/path/diagnostic.symvers STOCK=/path/qcom_spss.ko \
PROVIDER_DIR=/path/verified-original-modules \
COMPILED_PROVIDER_DIR=/path/new-provider-review/matched \
SOURCE_VERIFIED_ABIS=/path/kernel-provider-batch-abis.json \
TEST_PYTHON=/path/venv/bin/python OUT=/path/new-candidate \
bash tools/build_qcom_spss.sh
~~~

A tabela diagnóstica é usada para os símbolos ainda sem compilação independente. O script recusa CRCs diferentes para as entradas verificadas. / The diagnostic table supplies symbols without independent source builds. The script rejects differing CRCs for verified entries.

A [sondagem estática de `get_spss_image_size`](../validation/qcom-spss-rea-function-review.json) no binário original registrou a chamada de mapeamento, leitura, desmontagem do mapeamento e a multiplicação por quatro. Os tipos exibidos pelo descompilador são inferidos. O pacote completo de evidências permanece no cache local. / The complete evidence bundle remains in the local cache. No hardware execution was performed.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qcom-spss-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
