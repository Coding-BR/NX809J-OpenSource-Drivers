# adsp_sleepmon · Source review / Revisão de fontes

| File / Arquivo | Source / Fonte | Revision / Revisão | License / Licença | SHA-256 |
|---|---|---|---|---|
| [adsp_sleepmon-oneplus.c](../nx809j-offline-qcom-batch/adsp_sleepmon-oneplus.c) | [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/adsp_sleepmon.c) | `d56830f69fa7cdda22716d65c8a7c89848938cf2` | GPL-2.0-only | `74d05e689d1935ae5e6facce834492f834879c8cf071757aa3e456783464633a` |
| [smem_abi_probe.c](../nx809j-smp2p-sleepstate/abi-probe/smem_abi_probe.c) | Local type probe / Sondagem local | This repository / Este repositório | GPL-2.0-only | `ce06f6c0d0a2cb8501b8598ce6b397333880ff5f5afb838a657314ab8202533c` |
| `include/linux/soc/qcom/smem.h` | Local prepared kernel tree / Árvore local preparada | Linux 6.12.23 build tree | GPL-2.0 | `5c4b07427039f105c07a5a9276f94d351ad3d56ebee8c75e6542d668e01c5bec` |

The [candidate](../../drivers/offline_qcom_batch/adsp_sleepmon.c) is identical to the pinned OnePlus file. Its Git blob is `5f485bce90b8ece3a272a9bff8074732f9cb4f50`. The [SMEM review](../../validation/adsp-sleepmon-smem-review.json) compares the header probe with the stock import. The provider identity remains inferred from the dependency and local source.

O candidato é idêntico ao arquivo OnePlus fixado. A revisão SMEM compara a sondagem de cabeçalho com a importação original. A identidade do provedor permanece inferida pela dependência e pela fonte local.
