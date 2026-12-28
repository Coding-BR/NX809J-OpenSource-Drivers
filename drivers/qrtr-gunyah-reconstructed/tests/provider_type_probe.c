// SPDX-License-Identifier: GPL-2.0-only
// Offline type probe. Never load.
#include <linux/module.h>
#include <linux/gunyah/gh_dbl.h>
#include <linux/gunyah/gh_rm_drv.h>
#include <linux/gunyah_qtvm.h>
#include <linux/firmware/qcom/qcom_scm.h>
#include "qrtr.h"
void *gh_dbl_tx_register(enum gh_dbl_label label) { return NULL; }
void *gh_dbl_rx_register(enum gh_dbl_label label, dbl_rx_cb_t rx_cb, void *priv) { return NULL; }
int gh_dbl_tx_unregister(void *dbl_client_desc) { return -ENOSYS; }
int gh_dbl_rx_unregister(void *dbl_client_desc) { return -ENOSYS; }
int gh_dbl_send(void *dbl_client_desc, uint64_t *newflags, const unsigned long flags) { return -ENOSYS; }
int ghd_rm_get_vmid(enum gh_vm_names vm_name, gh_vmid_t *vmid) { return -ENOSYS; }
int ghd_rm_mem_reclaim(gh_memparcel_handle_t handle, u8 flags) { return -ENOSYS; }
int ghd_rm_mem_share(u8 mem_type, u8 flags, gh_label_t label, struct gh_acl_desc *acl_desc,
                     struct gh_sgl_desc *sgl_desc, struct gh_mem_attr_desc *mem_attr_desc,
                     gh_memparcel_handle_t *handle) { return -ENOSYS; }
int gunyah_qtvm_register_notifier(struct notifier_block *nb) { return -ENOSYS; }
int gunyah_qtvm_unregister_notifier(struct notifier_block *nb) { return -ENOSYS; }
int qrtr_endpoint_register(struct qrtr_endpoint *ep, unsigned int net_id, bool rt,
                           struct qrtr_array *no_wake) { return -ENOSYS; }
void qrtr_endpoint_unregister(struct qrtr_endpoint *ep) { }
int qrtr_endpoint_post(struct qrtr_endpoint *ep, const void *data, size_t len) { return -ENOSYS; }
int qrtr_peek_pkt_size(const void *data) { return -ENOSYS; }
int qcom_scm_assign_mem(phys_addr_t mem_addr, size_t mem_sz, u64 *srcvm,
                        const struct qcom_scm_vmperm *newvm, unsigned int dest_cnt) { return -ENOSYS; }
EXPORT_SYMBOL(gh_dbl_tx_register);
EXPORT_SYMBOL(gh_dbl_rx_register);
EXPORT_SYMBOL(gh_dbl_tx_unregister);
EXPORT_SYMBOL(gh_dbl_rx_unregister);
EXPORT_SYMBOL(gh_dbl_send);
EXPORT_SYMBOL(ghd_rm_get_vmid);
EXPORT_SYMBOL(ghd_rm_mem_reclaim);
EXPORT_SYMBOL(ghd_rm_mem_share);
EXPORT_SYMBOL(gunyah_qtvm_register_notifier);
EXPORT_SYMBOL(gunyah_qtvm_unregister_notifier);
EXPORT_SYMBOL(qrtr_endpoint_register);
EXPORT_SYMBOL(qrtr_endpoint_unregister);
EXPORT_SYMBOL(qrtr_endpoint_post);
EXPORT_SYMBOL(qrtr_peek_pkt_size);
EXPORT_SYMBOL(qcom_scm_assign_mem);
MODULE_LICENSE("GPL");
