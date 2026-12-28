# bcl_pmic5 · Fontes / Sources

A base é a [revisão fixa do OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). A seleção de recursos OnePlus foi removida e o callback de limites térmicos no auxiliar de mudança de modo foi ajustado conforme as instruções do módulo original. Os hashes e caminhos estão em [sources.json](sources.json) e as alterações em [reconstruction.patch](reconstruction.patch).

The base is the [pinned OnePlus SM8850 revision](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). OnePlus feature selection was removed and the trip-setting callback in the mode helper was adjusted to match the original module's instructions. Hashes and paths are in [sources.json](sources.json) and changes are in [reconstruction.patch](reconstruction.patch).

## Preservação e documentação / Preservation and documentation

Os originais da revisão fixa foram preservados em [upstream-bcl_pmic5.c](upstream-bcl_pmic5.c) e [upstream-thermal_zone_internal.h](upstream-thermal_zone_internal.h). Os SHA-256 foram conferidos contra [sources.json](sources.json). Ambos mantêm os avisos GPL-2.0-only. / The pinned originals were preserved and their SHA-256 hashes verified against the manifest.

A [documentação térmica oficial do Linux 6.12](https://docs.kernel.org/6.12/driver-api/thermal/sysfs-api.html) foi consultada para os callbacks de zonas e limites. O cabeçalho local do kernel `/tmp/nx809j-full-build.4aQEXq/kernel/drivers/thermal/thermal_core.h` foi usado na sondagem de layouts, GPL-2.0 conforme o arquivo, SHA-256 `c594ce51d8fe183899576f5b33415df83e14139ddbd434ba0776ea70cc98879e`. A revisão exata da árvore local não foi estabelecida. / The official thermal documentation was reviewed for zone and trip callbacks. The local thermal core header was used to probe layouts.

A [leitura do aparelho](../../validation/qcom-ipc-logging-live-ownership.json) identificou `qcom_ipc_logging` como proprietário dos símbolos IPC. O binário e os CRCs em execução seguem sem comparação direta. / Read-only device evidence identified the IPC symbol owner. Its binary and live CRCs remain unavailable for direct comparison.
