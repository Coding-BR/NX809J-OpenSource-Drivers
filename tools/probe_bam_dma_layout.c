// SPDX-License-Identifier: GPL-2.0-only
/* Offline layout probe. This object must never be loaded. */
#include "bam_dma.c"
#define OFF(t, f) const unsigned long off_##t##_##f = offsetof(struct t, f)
OFF(bam_chan, vc);
OFF(bam_chan, bdev);
OFF(bam_chan, id);
OFF(bam_chan, slave);
OFF(bam_chan, paused);
OFF(bam_chan, reconfigure);
OFF(virt_dma_chan, chan);
OFF(virt_dma_chan, lock);
OFF(virt_dma_chan, desc_issued);
OFF(bam_device, regs);
OFF(bam_device, dev);
OFF(bam_device, ee);
OFF(bam_device, layout);
OFF(bam_device, ipc_log_dma);
OFF(device, power);
OFF(dev_pm_info, usage_count);
OFF(dev_pm_info, last_busy);
const unsigned long size_dma_slave_config = sizeof(struct dma_slave_config);
const unsigned long size_reg_offset_data = sizeof(struct reg_offset_data);
const unsigned long index_bam_p_halt = BAM_P_HALT;
MODULE_LICENSE("GPL");
