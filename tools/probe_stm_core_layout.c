// SPDX-License-Identifier: GPL-2.0
/* Offline STM layout probe. Never load this object. */
#include <linux/module.h>
#include <linux/stm.h>
#include "stm.h"
#define OFF(t, f) const unsigned long off_##t##_##f = offsetof(struct t, f)
OFF(stm_data, packet);
OFF(stm_source_data, src);
OFF(stm_source_device, link);
OFF(stm_source_device, output);
OFF(stm_output, nr_chans);
OFF(stm_device, pdrv);
OFF(stm_device, data);
OFF(stm_protocol_driver, write);
MODULE_LICENSE("GPL");
