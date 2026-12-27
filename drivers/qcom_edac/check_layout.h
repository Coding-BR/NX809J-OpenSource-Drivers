/* SPDX-License-Identifier: GPL-2.0 */
/* Check the SM8850 LLCC fields accessed by the NX809J EDAC consumer. */
#include "include/linux/soc/qcom/llcc-qcom.h"

static_assert(offsetof(struct llcc_drv_data, regmaps) == 0);
static_assert(offsetof(struct llcc_drv_data, bcast_regmap) == 0x08);
static_assert(offsetof(struct llcc_drv_data, edac_reg_offset) == 0x20);
static_assert(offsetof(struct llcc_drv_data, num_banks) == 0x64);
static_assert(offsetof(struct llcc_drv_data, ecc_irq) == 0x70);
