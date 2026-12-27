# System helpers · Fontes / Sources

- [hung_task_enh](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/hung_task_enh.c) uses the pinned [WALT header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/sched/walt.h).
- [qcom_ramdump](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/qcom_ramdump.c) uses the pinned [RAM dump header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/soc/qcom/qcom_ramdump.h).
- The hung-task build also checks the [Android Common trace hook](https://github.com/aosp-mirror/kernel_common/blob/105b5745f1d771060aa9fb7f75821f69bb2298fd/include/trace/hooks/hung_task.h).

[Manifest](sources.json) records the source URLs, Git blobs and SHA-256 hashes. The build enables the corresponding configuration declarations locally. RAM dump uses the original source path in compiler metadata. / O manifesto registra os endereços e hashes. A compilação habilita as declarações de configuração localmente e reproduz o caminho original do RAM dump nos metadados.

[Relatório / Report](../../docs/system-helpers-reconstruction.md)
