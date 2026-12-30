# qptf · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qptf-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline aprovada.** O framework agrega energia e potência em uma hierarquia de zonas. As 39/39 funções, 29/29 CRCs de importação, 12/12 exportações e seções e relocações normalizadas coincidem com o original. A assinatura local Coding-BR PKCS#7 foi verificada. Seis verificações de agregação com árvores simuladas passaram.

A correspondência também fornece uma referência reconstruída para os consumidores qti_ptd_share e qti_power_telemetry. O prefixo de release de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel, a integração com os consumidores e a operação com hardware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-qptf/SOURCE.md) · [Código](../drivers/qptf/) · [Auditoria](../validation/qptf-candidate.json) · [Funções](../validation/qptf-function-comparison.json) · [Seções](../validation/qptf-runtime-comparison.json) · [Certificado](../certificates/coding-br-qptf.pem)

## English

**Offline match approved.** The framework aggregates energy and power in a hierarchy of zones. All 39 functions, 29 import CRCs, 12 exports, and normalized sections and relocations match the original. The local Coding-BR PKCS#7 signature was verified. Six aggregation checks using simulated trees passed.

This also provides a reconstructed reference for qti_ptd_share and qti_power_telemetry. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance, consumer integration and hardware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-qptf/SOURCE.md) · [Code](../drivers/qptf/) · [Audit](../validation/qptf-candidate.json) · [Functions](../validation/qptf-function-comparison.json) · [Sections](../validation/qptf-runtime-comparison.json) · [Certificate](../certificates/coding-br-qptf.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qptf.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qptf.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Revisão estrita offline / Strict offline review

A comparação com provedores recompilados passou em 39/39 funções brutas, 29 CRCs do kernel, 0 CRCs de módulos e 12 exportações. As seções e relocações normalizadas e as dependências coincidiram. Esta candidata não foi assinada ou instalada nesta revisão. A operação física permanece sem teste nesta revisão. Os ensaios anteriores permanecem como histórico.

The comparison with rebuilt providers matched raw functions, kernel and module CRCs, exports, normalized sections and relocations, and dependencies. This revision was unsigned and uninstalled. Physical behavior remains untested for this revision. Earlier trials remain historical.

[Relatório / Report](../validation/qptf-strict-upgrade-candidate.json) · [Fontes / Sources](../references/nx809j-qptf-source-abi/evidence.json) · [Comparações / Comparisons](../validation/strict-provider-upgrades/qptf/)
