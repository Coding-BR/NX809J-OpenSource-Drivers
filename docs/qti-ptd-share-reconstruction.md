# qti_ptd_share · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-ptd-share-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** 8/8 funções, 24/24 CRCs de importação e seções e relocações normalizadas coincidem. Não há exportações. A assinatura local Coding-BR PKCS#7 foi verificada. O módulo compartilha informações de energia e potência em memória SMEM. O teste local exercita o formato dos registros e erros de entrada. Os acessos SMEM usam campos compactados e exigem revisão de alinhamento e limites antes de qualquer teste no aparelho.

Os CRCs de qptf foram conferidos com o provedor original. A propriedade de símbolos de IPC e, quando aplicável, SMEM foi inferida dos metadados do original. A compilação habilitou os cabeçalhos de telemetria e logs. O prefixo de release de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e a operação com hardware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-qti-ptd-share/SOURCE.md) · [Código](../drivers/qti_ptd_share/) · [Auditoria](../validation/qti-ptd-share-candidate.json) · [Funções](../validation/qti-ptd-share-function-comparison.json) · [Provedores](../validation/qti-ptd-share-provider-abi.json) · [Certificado](../certificates/coding-br-qti-ptd-share.pem)

## English

**Offline comparison passed, with ABI review pending.** All 8 functions, 24 import CRCs and normalized sections and relocations match. There are no exports. The local Coding-BR PKCS#7 signature was verified. The module shares energy and power information through SMEM. The host test exercises record layout and input errors. Packed SMEM fields require alignment and bounds review before any device test.

The qptf CRCs were checked against the original provider. IPC and, where applicable, SMEM symbol ownership was inferred from original metadata. The build enabled telemetry and logging headers. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and hardware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-qti-ptd-share/SOURCE.md) · [Code](../drivers/qti_ptd_share/) · [Audit](../validation/qti-ptd-share-candidate.json) · [Functions](../validation/qti-ptd-share-function-comparison.json) · [Providers](../validation/qti-ptd-share-provider-abi.json) · [Certificate](../certificates/coding-br-qti-ptd-share.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_ptd_share.ko QPTF_PROVIDER=/path/qptf.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qti_ptd_share.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qti-ptd-share-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.

## Revisão estrita offline / Strict offline review

Coincidiram 8/8 funções, 10 CRCs do kernel, 14 CRCs de módulos, dependências e seções normalizadas. A candidata não foi assinada nem instalada nesta revisão. / The candidate was unsigned and uninstalled. Physical operation remains untested for this revision.

[Relatório](../validation/qti-ptd-share-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qti-ptd-share-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/qti-ptd-share/)
