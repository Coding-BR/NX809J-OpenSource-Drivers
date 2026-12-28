// SPDX-License-Identifier: GPL-2.0-only
/* Offline layout probe. Never load this object. */
#include "qcom_glink_memshare.c"
#define OFF(t, f) const unsigned long off_##t##_##f = offsetof(struct t, f)
OFF(qcom_glink_mem_entry, dev);
OFF(qcom_glink_mem_entry, va);
OFF(qcom_glink_mem_entry, dma);
OFF(qcom_glink_mem_entry, len);
OFF(qcom_glink_mem_entry, da);
OFF(qcom_glink_mem_entry, node);
const unsigned long size_qcom_glink_mem_entry = sizeof(struct qcom_glink_mem_entry);
MODULE_LICENSE("GPL");
