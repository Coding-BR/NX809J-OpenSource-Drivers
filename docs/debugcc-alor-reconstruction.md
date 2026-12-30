# debugcc-alor · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](debugcc-alor-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com revisão dos provedores pendente.** Relógios de depuração Alor. 2/2 funções, 12/12 CRCs de importação, 0/0 exportações e seções e relocações normalizadas coincidem. A assinatura Coding-BR PKCS#7 foi verificada na candidata anterior. Passaram 9 verificações de tabelas e 106 cenários ARM64 com provedores simulados. Duas compilações limpas coincidiram.

Os provedores dos símbolos de depuração de relógio e do relógio dummy foram inferidos pelos metadados do original. Os binários originais desses provedores não estão disponíveis. O vermagic e os metadados coincidem na configuração isolada. O BTF não foi gerado por falta de vmlinux. A candidata desta revisão não foi assinada. A aceitação pelo kernel e a operação com hardware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-debugcc-alor/SOURCE.md) · [Código](../drivers/debugcc-alor/) · [Auditoria](../validation/debugcc-alor-candidate.json) · [Funções](../validation/debugcc-alor-function-comparison.json) · [Seções](../validation/debugcc-alor-runtime-comparison.json) · [Certificado](../certificates/coding-br-debugcc-alor.pem)

## English

**Offline comparison passed with provider review pending.** Alor debug clocks. All 2 functions, 12 import CRCs, 0 exports, and normalized sections and relocations match. The earlier candidate’s Coding-BR PKCS#7 signature was verified. Nine table checks and 106 ARM64 scenarios with mocked providers passed. Two clean builds matched.

Provider ownership for debug clock and dummy clock symbols was inferred from original metadata. Original provider binaries are unavailable. Vermagic and metadata match in the isolated configuration. BTF was not generated without vmlinux. The candidate in this review was not signed. Kernel acceptance and hardware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-debugcc-alor/SOURCE.md) · [Code](../drivers/debugcc-alor/) · [Audit](../validation/debugcc-alor-candidate.json) · [Functions](../validation/debugcc-alor-function-comparison.json) · [Sections](../validation/debugcc-alor-runtime-comparison.json) · [Certificate](../certificates/coding-br-debugcc-alor.pem)

[Nova revisão / New review](../validation/debugcc-alor-offline-review.json) · [ARM64](../validation/debugcc-alor-offline-arm64.json) · [CRCs](../validation/debugcc-alor-offline-versions.json) · [Runtime](../validation/debugcc-alor-offline-runtime.json) · [Metadados / Metadata](../validation/debugcc-alor-offline-metadata.json)

SHA-256 `73a7d76ce48d1f27679c42c0215b82f8fac45aa9e2b1e8a59179c574fd55af75`.

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/debugcc-alor.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_debugcc_alor.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-debugcc-alor-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.

## Revisão estrita offline / Strict offline review

A comparação com provedores recompilados passou em 2/2 funções brutas, 7 CRCs do kernel, 5 CRCs de módulos e 0 exportações. As seções e relocações normalizadas e as dependências coincidiram. Esta candidata não foi assinada ou instalada nesta revisão. A operação física permanece sem teste nesta revisão. Os ensaios anteriores permanecem como histórico.

The comparison with rebuilt providers matched raw functions, kernel and module CRCs, exports, normalized sections and relocations, and dependencies. This revision was unsigned and uninstalled. Physical behavior remains untested for this revision. Earlier trials remain historical.

[Relatório / Report](../validation/debugcc-alor-strict-upgrade-candidate.json) · [Fontes / Sources](../references/nx809j-debugcc-alor-source-abi/evidence.json) · [Comparações / Comparisons](../validation/strict-provider-upgrades/debugcc-alor/)
