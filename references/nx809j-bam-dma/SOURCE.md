# BAM DMA · Fontes / Sources

## Base utilizada / Base used

- [BAM DMA do OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/dma/qcom/bam_dma.c), revisão / revision `d56830f69fa7cdda22716d65c8a7c89848938cf2`, GPL-2.0-only. Original preservado / preserved in [upstream-bam_dma.c](upstream-bam_dma.c), SHA-256 `5521b42718df679a177b4294bdc0eb0bbee79862f0d9bb03d456e4ae91715ffd`.
- [Cabeçalho de trace](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/dma/qcom/bam_dma_trace.h) e [cabeçalho de logging](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/ipc_logging.h), mesma revisão, GPL-2.0-only conforme os arquivos. Os caminhos e hashes estão em [sources.json](sources.json). / Trace and logging headers from the same revision. Paths and hashes are in the manifest.
- [Alteração local opcional](runtime-pm.patch) substitui cinco chamadas de `pm_runtime_get_sync` por `pm_runtime_resume_and_get`. A primeira incrementa o contador mesmo se a retomada falhar. A segunda desfaz esse incremento na falha. A fonte principal preserva as chamadas originais. A variante opcional cobre liberação, pausa, retomada, interrupção e início de DMA. / The primary source retains the original calls. The optional change balances the usage count on failed resumes in free, pause, resume, interrupt and DMA-start paths.

## Referências consultadas / References reviewed

- [Documentação oficial de gerenciamento de energia do Linux 6.12](https://docs.kernel.org/6.12/power/runtime_pm.html), descrição das duas funções. / Official Linux 6.12 runtime PM documentation, including both helpers.
- Cabeçalho local `/tmp/nx809j-full-build.4aQEXq/kernel/include/linux/pm_runtime.h`, GPL-2.0-only, SHA-256 `973da8d3127e9e3d788bea64a491fb04e68a51fec6f95e672d280de13410b87b`. Usado para compilar os helpers e verificar os layouts. A revisão exata da árvore local não foi estabelecida. / Used to compile helpers and check layouts. The exact local tree revision is unconfirmed.
- [Evidência de propriedade do logging](../../validation/qcom-ipc-logging-live-ownership.json) registra símbolos observados no aparelho em leitura. O binário do provedor e os CRCs ao vivo não foram obtidos. / Read-only device evidence identifies symbol ownership. The provider binary and live CRC values were not obtained.
