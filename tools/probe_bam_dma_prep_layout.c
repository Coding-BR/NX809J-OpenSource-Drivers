// SPDX-License-Identifier: GPL-2.0-only
/* Offline layout probe. Never load this object. */
#include "bam_dma.c"
#include <linux/scatterlist.h>
#define OFF(t, f) const unsigned long off_##t##_##f = offsetof(struct t, f)
OFF(scatterlist, length);
OFF(scatterlist, dma_address);
#ifdef CONFIG_NEED_SG_DMA_LENGTH
OFF(scatterlist, dma_length);
#else
const unsigned long off_scatterlist_dma_length = offsetof(struct scatterlist, length);
#endif
const unsigned long size_scatterlist = sizeof(struct scatterlist);
OFF(bam_async_desc, length);
OFF(dma_async_tx_descriptor, chan);
OFF(dma_async_tx_descriptor, tx_submit);
OFF(dma_async_tx_descriptor, desc_free);
OFF(virt_dma_desc, tx_result);
