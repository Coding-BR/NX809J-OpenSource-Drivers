# Provedores SM8850 / SM8850 providers

## Português

Cinco arquivos das árvores públicas [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/tree/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4) foram compilados contra o kernel preparado do projeto. O lote encontrou 16 exportações com CRC coincidente em 136 importações dos 305 módulos vendor_dlkm originais. Os hashes dos 305 módulos são verificados antes da comparação. O [relatório](../validation/sm8850-vendor-provider-batch-abis.json) conserva também divergências, quando presentes.

Os arquivos são gh_msgq.c, mem_buf_dma_buf.c, qcom_sg_ops.c, ipc_logging.c e ipc_logging_debug.c. Os Makefiles associam esses objetos a gh_msgq, mem_buf_dev, qcom_dma_heaps e qcom_ipc_logging. O núcleo IPC veio da [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). A [comparação com os binários originais](../validation/smmu-stock-provider-ownership.json) confirma nove exportações nos três módulos de vendor_boot. Os dois objetos de IPC logging também reproduzem 20/20 CRCs de exportação de qcom_ipc_logging, conforme o [relatório](../validation/ipc-logging-source-provider-abis.json). Isso cobre a ABI desses símbolos e não comprova equivalência funcional dos módulos completos.

As [fontes e hashes](../references/nx809j-sm8850-vendor-providers/sources.json) e os [Makefiles consultados](../references/nx809j-sm8850-vendor-providers/build-metadata.json) estão registrados. A árvore SM8750 e a [árvore Google de 2024](https://android.googlesource.com/kernel/msm/+/91fde529708585fcda4f7a8da34f5eb9da9b163a/) foram pesquisadas antes. Os quatro CRCs de memória compilados da SM8750 e três da árvore Google divergiram do NX809J. Essas fontes anteriores não foram usadas no candidato.

## English

Five files from the public [LineageOS SM8850 tree](https://github.com/LineageOS/android_kernel_qcom_sm8850/tree/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4) were compiled against the prepared project kernel. The batch found 16 matching exports across 136 imports from the 305 original vendor_dlkm modules. All 305 module hashes are checked before comparison. The [report](../validation/sm8850-vendor-provider-batch-abis.json) also records any differences.

The files are gh_msgq.c, mem_buf_dma_buf.c, qcom_sg_ops.c, ipc_logging.c and ipc_logging_debug.c. The reviewed Makefiles associate these objects with gh_msgq, mem_buf_dev, qcom_dma_heaps and qcom_ipc_logging. The IPC core comes from [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). The [original binary comparison](../validation/smmu-stock-provider-ownership.json) confirms nine exports in the three vendor_boot modules. The two IPC logging objects also reproduce 20/20 export CRCs of qcom_ipc_logging, as shown in the [report](../validation/ipc-logging-source-provider-abis.json). This covers the symbols' ABI and does not establish full module behavior.

The [sources and hashes](../references/nx809j-sm8850-vendor-providers/sources.json) and [reviewed Makefiles](../references/nx809j-sm8850-vendor-providers/build-metadata.json) are recorded. The SM8750 tree and the [2024 Google tree](https://android.googlesource.com/kernel/msm/+/91fde529708585fcda4f7a8da34f5eb9da9b163a/) were investigated first. Four compiled memory CRCs from SM8750 and three from the Google tree differed from NX809J. Those earlier sources were not used in the candidate.

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
STOCK_MODULES=/path/verified-vendor-dlkm OUT=/path/new-batch \
bash tools/build_sm8850_vendor_providers.sh
python3 tools/verify_smmu_stock_providers.py --stock /path/smmu_proxy_dlkm.ko \
 --vendor-boot /path/full_vendor_boot --manifest /path/FULL_VENDOR_BOOT_MANIFEST.json \
 --source-report validation/sm8850-vendor-provider-batch-abis.json --output /path/new-ownership.json
~~~

Nenhum módulo é carregado. / No modules are loaded.
