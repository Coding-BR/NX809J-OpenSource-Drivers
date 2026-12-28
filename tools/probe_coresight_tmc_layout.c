// SPDX-License-Identifier: GPL-2.0-only
/* Offline layout probe. Never load this object. */
#include <linux/module.h>
#include "coresight-byte-cntr.h"
#define OFF(t, f) const unsigned long off_##t##_##f = offsetof(struct t, f)
OFF(byte_cntr, enable);
OFF(byte_cntr, read_active);
OFF(byte_cntr, block_size);
OFF(byte_cntr, irq_cnt);
OFF(byte_cntr, wq);
OFF(byte_cntr, byte_cntr_lock);
OFF(byte_cntr, tmcdrvdata);
OFF(byte_cntr, offset);
OFF(byte_cntr, total_size);
OFF(tmc_drvdata, size);
OFF(tmc_drvdata, memwidth);
OFF(etr_buf, size);
OFF(etr_buf, ops);
OFF(etr_buf_operations, get_data);
const unsigned long sizeof_tmc_drvdata = sizeof(struct tmc_drvdata);
MODULE_LICENSE("GPL");
