# Qualcomm MIPI OST reference sources

The following files were extracted from the published Linux kernel patches. Their Git blob hashes match the hashes advertised in the patches.

| File | Reference | Git blob |
|---|---|---|
| `p_ost-v2.c` | [Qualcomm patch v2, April 2023](https://lkml.iu.edu/2304.2/04194.html) | `fe99b68569d331a4b962a46e5314c1a84a401e1e` |
| `p_ost-v3.c` | [Qualcomm patch v3, October 2025](https://lkml.iu.edu/2510.2/08851.html) | `98bb62dfc5d3cb5b236b370709a62043aa32f8c5` |

Both files carry GPL-2.0-only notices and Qualcomm attribution. The [v4 patch](https://lkml.iu.edu/2510.3/00114.html) and [v6 patch](https://lkml.rescloud.iu.edu/hypermail/linux/kernel/2605.2/11200.html) were reviewed for changes. Their code was not used as a drop-in replacement.

The private `stm.h` in [the driver directory](../../drivers/stm_p_ost/) comes from [Linux stable v6.12.23](https://github.com/gregkh/linux/blob/v6.12.23/drivers/hwtracing/stm/stm.h). It supplies the internal STM protocol interface.

The NX809J module differs from both public patches. The candidate adapts the sources using the device binary and local emulation. See [the reconstruction record](../../docs/stm-p-ost-reconstruction.md).
