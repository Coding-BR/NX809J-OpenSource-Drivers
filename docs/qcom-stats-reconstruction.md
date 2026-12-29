# qcom_stats · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-stats-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

Para a comparação atual com provedores reconstruídos, consulte [clocks e estatísticas](clk-qcom-stats-recovery.md). O ensaio histórico usou outra compilação. / The [current source-provider comparison](clk-qcom-stats-recovery.md) uses a separate build.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo expõe estatísticas de sono e contadores Qualcomm. As 34/34 funções, 53/53 CRCs de importação, 11/11 exportações e as seções e relocações normalizadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada. Doze verificações de formato passaram no computador.

A propriedade de `qcom_smem_get`, `qmp_get` e `qmp_send` foi inferida como `smem` e `qcom_aoss`. Os binários originais desses provedores ainda precisam ser localizados. O original também declara `clk-qcom` em `depends`. A reconstrução não declara essa dependência e ainda não foi identificado um símbolo importado que a explique.

Os caminhos de diagnóstico foram combinados com a base NX769J. O código reproduz o registro do tracepoint e o uso de uma tabela de 20 entradas. Os caminhos de remoção do tracepoint e os limites da tabela exigem revisão antes de qualquer uso. A compilação usou uma tabela diagnóstica de símbolos. O prefixo de release de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e a operação no aparelho seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-qcom-stats/SOURCE.md) · [Código](../drivers/qcom_stats/) · [Auditoria](../validation/qcom-stats-candidate.json) · [Funções](../validation/qcom-stats-function-comparison.json) · [Seções](../validation/qcom-stats-runtime-comparison.json) · [Certificado](../certificates/coding-br-qcom-stats.pem)

## English

**Offline comparison passed, with ABI review pending.** The module exposes Qualcomm sleep statistics and counters. All 34 functions, 53 import CRCs, 11 exports, and normalized sections and relocations match. The local Coding-BR PKCS#7 signature was verified. Twelve host layout checks passed.

Ownership of `qcom_smem_get`, `qmp_get` and `qmp_send` was inferred as `smem` and `qcom_aoss`. The original provider binaries remain to be located. The original also lists `clk-qcom` in `depends`. The candidate lacks that dependency and no imported symbol explaining it has been identified.

The diagnostic paths were combined with the NX769J base. The code reproduces tracepoint registration and use of a 20-entry table. Tracepoint removal and table bounds require review before use. The build used a diagnostic symbol table. The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and device operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-qcom-stats/SOURCE.md) · [Code](../drivers/qcom_stats/) · [Audit](../validation/qcom-stats-candidate.json) · [Functions](../validation/qcom-stats-function-comparison.json) · [Sections](../validation/qcom-stats-runtime-comparison.json) · [Certificate](../certificates/coding-br-qcom-stats.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_stats.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_stats.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qcom-stats-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
