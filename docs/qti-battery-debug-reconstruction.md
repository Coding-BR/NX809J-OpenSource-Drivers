# qti_battery_debug · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-battery-debug-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** Expõe informações de depuração da bateria e votáveis por PMIC GLINK. As 21/21 funções, os 32/32 CRCs de importação, as 0 exportações e as seções e relocações comparadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada. Doze verificações de formato de mensagem passaram no computador.

Os três CRCs de PMIC GLINK coincidem com as exportações do binário original `qti_pmic_glink`.

A compilação usou uma tabela diagnóstica de símbolos. O prefixo de release de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e o funcionamento com o firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-qti-battery-debug/SOURCE.md) · [Código](../drivers/qti_battery_debug/) · [Auditoria](../validation/qti-battery-debug-candidate.json) · [Funções](../validation/qti-battery-debug-function-comparison.json) · [Seções](../validation/qti-battery-debug-runtime-comparison.json) · [Provedores](../validation/qti-battery-debug-provider-abi.json) · [Certificado](../certificates/coding-br-qti-battery-debug.pem)

## English

**Offline comparison passed.** Exposes battery debug and votable information over PMIC GLINK. All 21 functions, 32 import CRCs, 0 exports, and compared sections and relocations match. The local Coding-BR PKCS#7 signature was verified. Twelve host message layout checks passed.

The three PMIC GLINK CRCs match exports from the original `qti_pmic_glink` binary.

The build used a diagnostic symbol table. The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and firmware operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-qti-battery-debug/SOURCE.md) · [Code](../drivers/qti_battery_debug/) · [Audit](../validation/qti-battery-debug-candidate.json) · [Functions](../validation/qti-battery-debug-function-comparison.json) · [Sections](../validation/qti-battery-debug-runtime-comparison.json) · [Providers](../validation/qti-battery-debug-provider-abi.json) · [Certificate](../certificates/coding-br-qti-battery-debug.pem)

## Reproduzir / Reproduce

~~~sh
DRIVER=qti_battery_debug KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build \
SYMVERS=/path/diagnostic.symvers STOCK=/path/qti_battery_debug.ko \
GLINK_PROVIDER=/path/qti_pmic_glink.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_glink_candidates.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.
