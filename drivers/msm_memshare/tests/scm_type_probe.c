// SPDX-License-Identifier: GPL-2.0-only
// Compare the public declaration only. Never load this module.
#include <linux/module.h>
#include <linux/firmware/qcom/qcom_scm.h>
int qcom_scm_assign_mem(phys_addr_t mem_addr, size_t mem_sz, u64 *srcvm,
                        const struct qcom_scm_vmperm *newvm, unsigned int dest_cnt)
{
	return -EINVAL;
}
EXPORT_SYMBOL(qcom_scm_assign_mem);
MODULE_LICENSE("GPL");
