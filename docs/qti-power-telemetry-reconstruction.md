# qti_power_telemetry · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-power-telemetry-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** 22/22 funções, 50/50 CRCs de importação e seções e relocações normalizadas coincidem. Não há exportações. A assinatura local Coding-BR PKCS#7 foi verificada. O módulo lê dados SDAM e expõe canais de potência. O teste local cobre a decodificação de 40 bits e a leitura de energia e potência. O cálculo de médias depende de períodos e contagens válidos. Os caminhos de interrupção e leitura NVMEM exigem revisão com o hardware.

Os CRCs de qptf foram conferidos com o provedor original. A propriedade de símbolos de IPC e, quando aplicável, SMEM foi inferida dos metadados do original. A compilação habilitou os cabeçalhos de telemetria e logs. O prefixo de release de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e a operação com hardware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-qti-power-telemetry/SOURCE.md) · [Código](../drivers/qti_power_telemetry/) · [Auditoria](../validation/qti-power-telemetry-candidate.json) · [Funções](../validation/qti-power-telemetry-function-comparison.json) · [Provedores](../validation/qti-power-telemetry-provider-abi.json) · [Certificado](../certificates/coding-br-qti-power-telemetry.pem)

## English

**Offline comparison passed, with ABI review pending.** All 22 functions, 50 import CRCs and normalized sections and relocations match. There are no exports. The local Coding-BR PKCS#7 signature was verified. The module reads SDAM data and exposes power channels. The host test covers 40-bit decoding and energy and power getters. Average calculations depend on valid periods and counts. Interrupt and NVMEM paths require hardware review.

The qptf CRCs were checked against the original provider. IPC and, where applicable, SMEM symbol ownership was inferred from original metadata. The build enabled telemetry and logging headers. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and hardware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-qti-power-telemetry/SOURCE.md) · [Code](../drivers/qti_power_telemetry/) · [Audit](../validation/qti-power-telemetry-candidate.json) · [Functions](../validation/qti-power-telemetry-function-comparison.json) · [Providers](../validation/qti-power-telemetry-provider-abi.json) · [Certificate](../certificates/coding-br-qti-power-telemetry.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_power_telemetry.ko QPTF_PROVIDER=/path/qptf.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qti_power_telemetry.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qti-power-telemetry-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.

## Revisão estrita offline / Strict offline review

A comparação com provedores recompilados passou em 22/22 funções brutas, 45 CRCs do kernel, 5 CRCs de módulos e 0 exportações. As seções e relocações normalizadas e as dependências coincidiram. Esta candidata não foi assinada ou instalada nesta revisão. A operação física permanece sem teste nesta revisão. Os ensaios anteriores permanecem como histórico.

The comparison with rebuilt providers matched raw functions, kernel and module CRCs, exports, normalized sections and relocations, and dependencies. This revision was unsigned and uninstalled. Physical behavior remains untested for this revision. Earlier trials remain historical.

[Relatório / Report](../validation/qti-power-telemetry-strict-upgrade-candidate.json) · [Fontes / Sources](../references/nx809j-qti-power-telemetry-source-abi/evidence.json) · [Comparações / Comparisons](../validation/strict-provider-upgrades/qti-power-telemetry/)
