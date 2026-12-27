// SPDX-License-Identifier: GPL-2.0-only
/* Offline type probe only. Do not load. */
#include <linux/module.h>
#include <linux/device.h>
#include <linux/soc/qcom/smem.h>
#include <linux/soc/qcom/smem_state.h>
int qcom_smem_alloc(unsigned host, unsigned item, size_t size) { return 0; }
EXPORT_SYMBOL_GPL(qcom_smem_alloc);
void *qcom_smem_get(unsigned host, unsigned item, size_t *size) { return NULL; }
EXPORT_SYMBOL_GPL(qcom_smem_get);
struct qcom_smem_state *qcom_smem_state_get(struct device *dev, const char *id, unsigned *bit)
{ return NULL; }
EXPORT_SYMBOL_GPL(qcom_smem_state_get);
int qcom_smem_state_update_bits(struct qcom_smem_state *state, u32 mask, u32 value)
{ return 0; }
EXPORT_SYMBOL_GPL(qcom_smem_state_update_bits);
MODULE_LICENSE("GPL");
