# altmode-glink · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](altmode-glink-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** Trata mensagens de modos alternativos USB-C por PMIC GLINK. As 16/16 funções, os 42/42 CRCs de importação, as 5 exportações e as seções e relocações comparadas coincidem. A assinatura Coding-BR PKCS#7 da candidata anterior foi verificada. Doze verificações de formato de mensagem passaram no computador.

Uma leitura de `/proc/kallsyms` no NX809J confirmou que os três símbolos de logging e seus marcadores pertencem a `qcom_ipc_logging`. O binário original do provedor ainda não foi localizado. Os CRCs de importação coincidem em 40 módulos originais consultados entre 305 arquivos. Os valores dos CRCs não foram lidos do provedor em execução.

A compilação usou uma tabela diagnóstica de símbolos. Na revisão anterior o prefixo de release de `vermagic` diferia. O BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e o funcionamento com o firmware seguem sem teste. Nenhuma gravação ou instalação foi solicitada ao aparelho nesta revisão.

[Fontes](../references/nx809j-altmode-glink/SOURCE.md) · [Código](../drivers/altmode_glink/) · [Auditoria](../validation/altmode-glink-candidate.json) · [Funções](../validation/altmode-glink-function-comparison.json) · [Seções](../validation/altmode-glink-runtime-comparison.json) · [Provedores](../validation/altmode-glink-provider-abi.json) · [Certificado](../certificates/coding-br-altmode-glink.pem) · [Propriedade no aparelho](../validation/qcom-ipc-logging-live-ownership.json) · [CRCs dos consumidores](../validation/qcom-ipc-logging-consumers.json)

## English

**Offline comparison passed, with ABI review pending.** Handles USB-C alternate mode messages over PMIC GLINK. All 16 functions, 42 import CRCs, 5 exports, and compared sections and relocations match. The earlier candidate’s Coding-BR PKCS#7 signature was verified. Twelve host message layout checks passed.

A read-only `/proc/kallsyms` snapshot on the NX809J confirmed ownership of all three logging symbols and their markers by `qcom_ipc_logging`. The original provider binary remains unavailable. Import CRCs agree across 40 original consumers among 305 files. Live provider CRC values were not read.

The build used a diagnostic symbol table. The earlier `vermagic` release prefix differed. BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and firmware operation remain untested. This review used read-only device access. Nothing was installed.

[Sources](../references/nx809j-altmode-glink/SOURCE.md) · [Code](../drivers/altmode_glink/) · [Audit](../validation/altmode-glink-candidate.json) · [Functions](../validation/altmode-glink-function-comparison.json) · [Sections](../validation/altmode-glink-runtime-comparison.json) · [Providers](../validation/altmode-glink-provider-abi.json) · [Certificate](../certificates/coding-br-altmode-glink.pem) · [Live ownership](../validation/qcom-ipc-logging-live-ownership.json) · [Consumer CRCs](../validation/qcom-ipc-logging-consumers.json)

## Reproduzir / Reproduce

~~~sh
DRIVER=altmode-glink KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build \
SYMVERS=/path/diagnostic.symvers STOCK=/path/altmode-glink.ko \
GLINK_PROVIDER=/path/qti_pmic_glink.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_glink_candidates.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Revisão adicional / Additional review

Na configuração isolada, o vermagic e os metadados selecionados coincidem. Passaram 135 cenários de envio e 2.952 de callback em ARM64 com serviços simulados. A comparação inclui os bytes enviados, retornos, decisões de trabalho e formatos de log. Os argumentos formatados dos logs e a integração com firmware permanecem sem teste. Duas compilações limpas produziram o mesmo binário sem assinatura, SHA-256 `78a6bc3e844224bc226bceca1b552df96d7f92fea58b3396b3519c0ac5b61c36`.

In the isolated configuration, vermagic and selected metadata match. 135 send and 2,952 callback ARM64 scenarios passed with mocked services. The comparison covers transmitted bytes, returns, work decisions and log formats. Formatted log arguments and firmware integration remain untested. Two clean builds produced the same unsigned binary with the SHA-256 above. The logging provider ownership was confirmed by the read-only snapshot. Its binary remains unverified.

[Resumo](../validation/altmode-glink-offline-review.json) · [ARM64](../validation/altmode-glink-offline-arm64.json) · [Metadados](../validation/altmode-glink-offline-metadata.json) · [ABI](../validation/altmode-glink-offline-abi.json) · [Runtime](../validation/altmode-glink-offline-runtime.json).

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-altmode-glink-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
