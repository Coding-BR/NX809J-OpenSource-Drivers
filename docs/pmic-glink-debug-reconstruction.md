# pmic-glink-debug · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](pmic-glink-debug-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O módulo expõe controladores de depuração SPMI e I²C por PMIC GLINK. As 12/12 funções e os 28/28 CRCs de importação coincidem. As seções e relocações comparadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada.

Os três CRCs de `pmic_glink_register_client`, `pmic_glink_unregister_client` e `pmic_glink_write` coincidem com as exportações de `qti_pmic_glink`. Doze verificações de formato de mensagem passaram no computador.

A compilação usou uma tabela diagnóstica de símbolos. O prefixo de release de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e a comunicação com o firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-pmic-glink-debug/SOURCE.md) · [Código](../drivers/pmic_glink_debug/) · [Auditoria](../validation/pmic-glink-debug-candidate.json) · [Funções](../validation/pmic-glink-debug-function-comparison.json) · [Seções](../validation/pmic-glink-debug-runtime-comparison.json) · [Provedor](../validation/pmic-glink-debug-provider-abi.json) · [Certificado](../certificates/coding-br-pmic-glink-debug.pem)

## English

**Offline comparison passed.** The module exposes SPMI and I²C debug controllers over PMIC GLINK. All 12 functions and 28 import CRCs match. Compared sections and relocations match. The local Coding-BR PKCS#7 signature was verified.

The three CRCs for `pmic_glink_register_client`, `pmic_glink_unregister_client` and `pmic_glink_write` match `qti_pmic_glink` exports. Twelve host message layout checks passed.

The build used a diagnostic symbol table. The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and firmware communication remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-pmic-glink-debug/SOURCE.md) · [Code](../drivers/pmic_glink_debug/) · [Audit](../validation/pmic-glink-debug-candidate.json) · [Functions](../validation/pmic-glink-debug-function-comparison.json) · [Sections](../validation/pmic-glink-debug-runtime-comparison.json) · [Provider](../validation/pmic-glink-debug-provider-abi.json) · [Certificate](../certificates/coding-br-pmic-glink-debug.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/pmic-glink-debug.ko GLINK_PROVIDER=/path/qti_pmic_glink.ko \
OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python bash tools/build_pmic_glink_debug.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.
