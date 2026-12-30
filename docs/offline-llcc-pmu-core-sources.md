# Fontes da comparação offline / Offline comparison sources

Os arquivos locais e seus hashes exatos constam também em `references/nx809j-<módulo>-source-abi/sources.json`. Os avisos de licença foram preservados. Os links identificam as fontes utilizadas, com revisão fixa quando disponível. Makefiles locais descrevem a compilação diagnóstica. / Local file hashes are pinned in the corresponding manifests.

A comparação usa a [documentação oficial de módulos do Linux 6.12](https://docs.kernel.org/6.12/kbuild/modules.html). CRCs são gerados de objetos do kernel e de provedores reconstruídos quando aplicável. Os testes são locais, sem assinatura ou instalação. / Checks are local, unsigned and uninstalled.

## llcc-qcom

| Arquivo local | SHA-256 | Origem / Source | Licença / License |
|---|---|---|---|
| `drivers/llcc-qcom/drivers/soc/qcom/llcc-qcom.c` | `a3332fe68daa2f52d10c542b1f5f7629a4cd9c8c5926ba48fd1d6762263a99ff` | [Fonte / Source](https://raw.githubusercontent.com/OnePlusOSS/android_kernel_oneplus_sm8850/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/llcc-qcom.c) | GPL-2.0 |
| `drivers/llcc-qcom/include/linux/soc/qcom/llcc-qcom.h` | `b18b40e8baafe2b1eb729fc161be6febf068afb0ad767c6691f97ea46bab5f80` | [Fonte / Source](https://raw.githubusercontent.com/OnePlusOSS/android_kernel_oneplus_sm8850/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/soc/qcom/llcc-qcom.h) | GPL-2.0 |
| `drivers/llcc-qcom/include/soc/qcom/socinfo.h` | `5798e49514841c8e692e82e5fee8617e614f09efc28049d389353c90452e4314` | [Fonte / Source](https://raw.githubusercontent.com/OnePlusOSS/android_kernel_oneplus_sm8850/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/soc/qcom/socinfo.h) | GPL-2.0-only |
| `drivers/llcc-qcom/Makefile` | `083e7d0e07b188622a7d538ccacb2d8c728a7cf062b0e33ddec46f7bb0611a81` | Makefile local | conforme projeto / project |

[Manifesto ABI / ABI manifest](../references/nx809j-llcc-qcom-source-abi/) · [Relatório / Report](../validation/llcc-qcom-source-abi-candidate.json)

## qcom-llcc-pmu

| Arquivo local | SHA-256 | Origem / Source | Licença / License |
|---|---|---|---|
| `drivers/qcom_llcc_pmu/drivers/perf/qcom_llcc_pmu.c` | `033b5cab15f625d4219e90d8170cea46d53bc0f0d46e20c0bf1674dc3a0e049b` | [Fonte / Source](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/perf/qcom_llcc_pmu.c) | GPL-2.0-only |
| `drivers/qcom_llcc_pmu/include/linux/cpu_phys_log_map.h` | `3e59a807926dff85099b7b4422028bc080fa9c09774509ecc5defb336c5bb653` | [Fonte / Source](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/include/linux/cpu_phys_log_map.h) | GPL-2.0-only |
| `drivers/qcom_llcc_pmu/include/soc/qcom/qcom_llcc_pmu.h` | `07eb7c8bb26f1ec250b5dde94f444f326d1fb8b126e34112956c2740ade0b769` | [Fonte / Source](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/include/soc/qcom/qcom_llcc_pmu.h) | GPL-2.0-only |
| `drivers/qcom_llcc_pmu/Makefile` | `4faf4dae5cac1ad7c7902d4a6cf3208f6beeac1c080a1f1291c3daa1940de67b` | Makefile local | conforme projeto / project |

[Manifesto ABI / ABI manifest](../references/nx809j-qcom-llcc-pmu-source-abi/) · [Relatório / Report](../validation/qcom-llcc-pmu-source-abi-candidate.json)

## qcom-pmu-lib

| Arquivo local | SHA-256 | Origem / Source | Licença / License |
|---|---|---|---|
| `drivers/qcom-pmu-lib/Makefile` | `4b8c46c3bf6e00f53b44b7069a085cf9a54d69aee96b190bed927841ebd5e328` | Makefile local | conforme projeto / project |
| `drivers/qcom-pmu-lib/drivers/soc/qcom/dcvs/pmu_lib.c` | `bb80222229f298655e5a4453bac89fbfd13b749c228c4342ffd053df498925d1` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/dcvs/pmu_lib.c) | GPL-2.0-only |
| `drivers/qcom-pmu-lib/include/linux/cpu_phys_log_map.h` | `3e59a807926dff85099b7b4422028bc080fa9c09774509ecc5defb336c5bb653` | [Fonte / Source](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/include/linux/cpu_phys_log_map.h) | GPL-2.0-only |
| `drivers/qcom-pmu-lib/include/linux/qcom_scmi_vendor.h` | `d4f38b98f96b8a82f11dafad55e5fdee81568c8c698473388cd41ad13324e08b` | [Fonte / Source](https://raw.githubusercontent.com/OnePlusOSS/android_kernel_oneplus_sm8850/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/qcom_scmi_vendor.h) | GPL-2.0-only |
| `drivers/qcom-pmu-lib/include/soc/qcom/pmu_lib.h` | `a8ec64a550415dcd6e74a99e3ff6615cbf21d76b26a8ea5a8990fd76c1ca24c3` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/soc/qcom/pmu_lib.h) | GPL-2.0-only |
| `drivers/qcom-pmu-lib/include/soc/qcom/qcom_llcc_pmu.h` | `07eb7c8bb26f1ec250b5dde94f444f326d1fb8b126e34112956c2740ade0b769` | [Fonte / Source](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/include/soc/qcom/qcom_llcc_pmu.h) | GPL-2.0-only |

[Manifesto ABI / ABI manifest](../references/nx809j-qcom-pmu-lib-source-abi/) · [Relatório / Report](../validation/qcom-pmu-lib-source-abi-candidate.json)

## hung-task-enh

| Arquivo local | SHA-256 | Origem / Source | Licença / License |
|---|---|---|---|
| `drivers/hung_task_enh/Makefile` | `351baa3a2fca43003380999c5d820c4c6e03f0ffd8ca1291e7039ef0bbd39979` | Makefile local | conforme projeto / project |
| `drivers/hung_task_enh/hung_task_enh.c` | `8456ae1ea4328050b886b7f8c526a871678b6cf0ea0bc515e674f8e510111477` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/hung_task_enh.c) | GPL-2.0-only |
| `drivers/hung_task_enh/include/linux/sched/walt.h` | `f6d537eec3e6f3f76b51fcacbd1a3d6524a0b3608b0ecb367d001c72801981fa` | [Fonte / Source](https://raw.githubusercontent.com/OnePlusOSS/android_kernel_oneplus_sm8850/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/sched/walt.h) | GPL-2.0-only |

[Manifesto ABI / ABI manifest](../references/nx809j-hung-task-enh-source-abi/) · [Relatório / Report](../validation/hung-task-enh-source-abi-candidate.json)

## usb-f-cdev

| Arquivo local | SHA-256 | Origem / Source | Licença / License |
|---|---|---|---|
| `drivers/usb-f-cdev/Makefile` | `a7923fed1df02072a0c772a385962000c7fc79ac6995427f7f153e6b6ea4e2f9` | Makefile local | conforme projeto / project |
| `drivers/usb-f-cdev/f_cdev.c` | `90993fbe2d87afeaede6818b6798cb7a6546372fc9989dbf8ef0d2af85ef4d14` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/usb/gadget/function/f_cdev.c) | GPL-2.0-only |

[Manifesto ABI / ABI manifest](../references/nx809j-usb-f-cdev-source-abi/) · [Relatório / Report](../validation/usb-f-cdev-source-abi-candidate.json)

## gh-ctrl

| Arquivo local | SHA-256 | Origem / Source | Licença / License |
|---|---|---|---|
| `drivers/offline_qcom_batch/gh_ctrl.c` | `63b7bef54c5dd1c414cdf7c9fe9bb214e25ff682652dbe6ddb7669118459ca8e` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/virt/gunyah/gh_ctrl.c) | GPL-2.0-only |
| `references/nx809j-gh-ctrl-source-abi/Makefile` | `6a05944784e47598a15d4f07a13a51d0f7e5c321045f2e9adc66a454dd35e368` | Makefile local | conforme projeto / project |
| `drivers/offline_qcom_batch/private/hcall_ctrl.h` | `a6b704f96a595d487135780c9c89c0d80c119a618cc39802369053dcdd9d502e` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/virt/gunyah/hcall_ctrl.h) | GPL-2.0-only |
| `drivers/offline_qcom_batch/include/linux/gunyah/gh_ctrl.h` | `7b4e96aa52371005a4b68e0afdb053943ea033ac29891c97d6700dbdd3ed0bbf` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/gunyah/gh_ctrl.h) | GPL-2.0-only |
| `drivers/offline_qcom_batch/include/linux/gunyah/gh_errno.h` | `f9a68d76aa4c56a17fda7b5a14212e953a4c9cb53314c08a09e085d919d454fd` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/gunyah/gh_errno.h) | GPL-2.0-only |
| `drivers/offline_qcom_batch/include/linux/gunyah/gh_common.h` | `9fb6fcdae831cae26610fa1255d643c8db6f5b8928287e2a2a493ca85d034449` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/gunyah/gh_common.h) | GPL-2.0-only |
| `drivers/offline_qcom_batch/include/linux/gunyah/hcall_common.h` | `5cdb6be093f410cfd75a232ed8081cf29affca3e9e16065bf4bf09a0d11f35a0` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/include/linux/gunyah/hcall_common.h) | GPL-2.0-only |
| `drivers/offline_qcom_batch/include/asm/gunyah/hcall.h` | `9deb6066351926dff56a7125246fa6f7177abee79fecde2c09464313e4fdb4b0` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/arch/arm64/include/asm/gunyah/hcall.h) | GPL-2.0-only |

[Manifesto ABI / ABI manifest](../references/nx809j-gh-ctrl-source-abi/) · [Relatório / Report](../validation/gh-ctrl-source-abi-candidate.json)

## mem-hooks

| Arquivo local | SHA-256 | Origem / Source | Licença / License |
|---|---|---|---|
| `drivers/offline_qcom_batch/mem-hooks.c` | `372310266f460fa688b03903e2e8ed7f3e0471521bd335b1f3abafa288028bf9` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/mem-hooks.c) | GPL-2.0-only |
| `references/nx809j-mem-hooks-source-abi/Makefile` | `2cebfbdf6aebf9a7abc04eb12abb5fb74876f5b33db3e2ca623b43626d092dc0` | Makefile local | conforme projeto / project |

[Manifesto ABI / ABI manifest](../references/nx809j-mem-hooks-source-abi/) · [Relatório / Report](../validation/mem-hooks-source-abi-candidate.json)

## debug-regulator

| Arquivo local | SHA-256 | Origem / Source | Licença / License |
|---|---|---|---|
| `drivers/debug-regulator/Makefile` | `60ae806a6c100823922b0161a58a41d428c522056a9500747a5b780815a96fb0` | Makefile local | conforme projeto / project |
| `drivers/debug-regulator/drivers/regulator/debug-regulator.c` | `e3a7c3f30c3ab6e1a505b23d9abdec6cb7972d5090bf25a8722a5f72813bd8ed` | [Fonte / Source](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/regulator/debug-regulator.c) | GPL-2.0-only |
| `drivers/debug-regulator/include/linux/regulator/debug-regulator.h` | `a9510e4a15452c34b0c16457a66fd428f095f37002c32c221b5790d6ab3ab1ad` | [Fonte / Source](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/include/linux/regulator/debug-regulator.h) | GPL-2.0-only |

[Manifesto ABI / ABI manifest](../references/nx809j-debug-regulator-source-abi/) · [Relatório / Report](../validation/debug-regulator-source-abi-candidate.json)

## proxy-consumer

| Arquivo local | SHA-256 | Origem / Source | Licença / License |
|---|---|---|---|
| `drivers/proxy-consumer/Makefile` | `342d22265025742590186c45e79bc42dc501ca07051b4984e382222016dd980f` | Makefile local | conforme projeto / project |
| `drivers/proxy-consumer/drivers/regulator/proxy-consumer.c` | `77802e6d77447a6d7bfbab3735f92d3f9a7fd29766efadc8d9598cb7a5e9485f` | [Fonte / Source](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/regulator/proxy-consumer.c) | GPL-2.0-only |
| `drivers/proxy-consumer/include/linux/regulator/proxy-consumer.h` | `130df851f401836afdd8cb79a57710b9f4027af4bc93ac5aeadc381b658a3c3d` | [Fonte / Source](https://raw.githubusercontent.com/LineageOS/android_kernel_qcom_sm8850/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/include/linux/regulator/proxy-consumer.h) | GPL-2.0-only |

[Manifesto ABI / ABI manifest](../references/nx809j-proxy-consumer-source-abi/) · [Relatório / Report](../validation/proxy-consumer-source-abi-candidate.json)

## eud

| Arquivo local | SHA-256 | Origem / Source | Licença / License |
|---|---|---|---|
| `drivers/eud/Makefile` | `729181234fe2c1f2d7f670e850f2d3ba02aab8887f88287a1eb007aafeeacb51` | Makefile local | conforme projeto / project |
| `drivers/eud/eud.c` | `7937ee204f2d9c24a2f1126e88e49a654075ecc6e252fd525736a24bf725d91a` | [Fonte / Source](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/eud.c) | GPL-2.0-only |

[Manifesto ABI / ABI manifest](../references/nx809j-eud-source-abi/) · [Relatório / Report](../validation/eud-source-abi-candidate.json)

## qti-fixed-regulator

A candidata usa a base Linux local e adaptações QTI documentadas em [fontes e patches](../references/nx809j-qti-fixed-regulator/SOURCE.md). Os arquivos exatos e hashes constam no [manifesto ABI](../references/nx809j-qti-fixed-regulator-source-abi/). A comparação offline passou com os provedores debug-regulator e proxy-consumer reconstruídos. Não houve instalação nesta etapa. / The candidate uses the local Linux base and recorded QTI adaptations. Both source-built providers passed. No installation occurred in this stage.

## Telemetria CPUSS / CPUSS telemetry

As candidatas [cpuss_telemetry](../references/nx809j-cpuss-telemetry/SOURCE.md) e [qcom_cpuss_sleep_stats_v4](../references/nx809j-qcom-cpuss-sleep-stats-v4/SOURCE.md) usam as fontes OnePlus fixadas nesses registros. Os manifestos ABI incluem hashes locais e CRCs gerados de fonte. O segundo módulo foi comparado com o primeiro como provedor reconstruído. Sem instalação nesta etapa. / The pinned OnePlus sources passed offline comparisons with a rebuilt provider. No installation occurred in this stage.

## MPAM MSC

A fonte [OnePlus fixada](../references/nx809j-extended/SOURCE.md) foi compilada com o Makefile diagnóstico do [manifesto](../references/nx809j-mpam-msc-source-abi/). A comparação offline passou. / The pinned source passed offline comparison with the diagnostic Makefile.

## Alocação de cache / Cache allocation

A candidata [qcom_cache_allocation](../references/nx809j-qcom-cache-allocation/SOURCE.md) passou na comparação offline com provedores MPAM reconstruídos. A fonte foi adaptada e inclui caminhos `BUG_ON` inferidos. Esses caminhos exigem revisão antes de qualquer teste no aparelho. / The adapted source includes inferred `BUG_ON` paths that require review before device testing.

## SLC MPAM

A [fonte fixada](../references/nx809j-extended/SOURCE.md) foi compilada com os provedores platform-mpam e mpam-msc reconstruídos. Os arquivos e o Makefile estão no [manifesto ABI](../references/nx809j-slc-mpam-source-abi/). A comparação permanece offline. / The pinned source passed offline comparison with rebuilt providers.
