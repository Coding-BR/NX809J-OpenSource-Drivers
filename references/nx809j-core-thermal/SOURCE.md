# CoreSight TGU e alarme térmico / CoreSight TGU and thermal alarm

- [CoreSight TPDA](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/hwtracing/coresight/coresight-tpda.c) and its [TPDA](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/hwtracing/coresight/coresight-tpda.h), [TPDM](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/hwtracing/coresight/coresight-tpdm.h) and [trace ID](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/hwtracing/coresight/coresight-trace-id.h) headers.
- [CoreSight TGU, OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/hwtracing/coresight/coresight-tgu.c)
- [SPMI temperature alarm, OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/thermal/qcom/qcom-spmi-temp-alarm.c)
- [CoreSight private header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/hwtracing/coresight/coresight-priv.h) and [public header](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/coresight.h) from the same revision.
- The thermal build uses five private headers from [Android Common](https://github.com/aosp-mirror/kernel_common/tree/105b5745f1d771060aa9fb7f75821f69bb2298fd/drivers/thermal). Their hashes match the local kernel source used for the build.

All source files retain their original licenses. [Manifest](sources.json) records URLs and hashes. The build verifies the pinned inputs. / Os arquivos mantêm suas licenças originais. O manifesto registra endereços e hashes, conferidos antes da compilação.

[Relatório / Report](../../docs/core-thermal-reconstruction.md)
