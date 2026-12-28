// SPDX-License-Identifier: GPL-2.0-only
// Compare provider declarations offline. Never load this probe.
#include <linux/module.h>
#include "include/linux/firmware/qcom/qcom_scm.h"
#include "include/linux/soc/qcom/mdt_loader.h"
#include <linux/soc/qcom/smem.h>
#include <linux/soc/qcom/smem_state.h>
bool qcom_scm_is_available(void) { return false; }
void qcom_scm_pas_metadata_release(struct qcom_scm_pas_metadata *ctx,
                                    struct device *dev_32bit) { }
int qcom_scm_assign_mem(phys_addr_t mem_addr, size_t mem_sz, u64 *srcvm,
                        const struct qcom_scm_vmperm *newvm, unsigned int dest_cnt)
{ return -EINVAL; }
int qcom_scm_pas_auth_and_reset(u32 peripheral) { return -EINVAL; }
int qcom_scm_pas_shutdown(u32 peripheral) { return -EINVAL; }
int qcom_mdt_pas_init(struct device *dev, const struct firmware *fw,
                      const char *fw_name, int pas_id, phys_addr_t mem_phys,
                      struct qcom_scm_pas_metadata *ctx,
                      bool dma_phys_below_32b) { return -EINVAL; }
int qcom_mdt_load_no_init(struct device *dev, const struct firmware *fw,
                          const char *firmware, int pas_id, void *mem_region,
                          phys_addr_t mem_phys, size_t mem_size,
                          phys_addr_t *reloc_base) { return -EINVAL; }
int qcom_smem_state_update_bits(struct qcom_smem_state *state, u32 mask, u32 value)
{ return -EINVAL; }
int qcom_smem_bust_hwspin_lock_by_host(unsigned int host) { return -EINVAL; }
EXPORT_SYMBOL(qcom_scm_is_available);
EXPORT_SYMBOL(qcom_scm_pas_metadata_release);
EXPORT_SYMBOL(qcom_scm_assign_mem);
EXPORT_SYMBOL(qcom_scm_pas_auth_and_reset);
EXPORT_SYMBOL(qcom_scm_pas_shutdown);
EXPORT_SYMBOL(qcom_mdt_pas_init);
EXPORT_SYMBOL(qcom_mdt_load_no_init);
EXPORT_SYMBOL(qcom_smem_state_update_bits);
EXPORT_SYMBOL(qcom_smem_bust_hwspin_lock_by_host);
MODULE_LICENSE("GPL");
