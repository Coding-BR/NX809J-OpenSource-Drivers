// SPDX-License-Identifier: GPL-2.0-only
/* Offline CRC probe. qrtr_node is from the pinned Qualcomm source in SOURCE.md. */
#include <linux/module.h>
#include <linux/skbuff.h>
#include "qrtr.h"
#include "qcom_glink_vendor.h"
#include <linux/kthread.h>
#include <linux/xarray.h>
#include <linux/pm_wakeup.h>
struct qrtr_node {
	struct mutex ep_lock;
	struct qrtr_endpoint *ep;
	struct kref ref;
	unsigned int nid;
	unsigned int net_id;
	atomic_t hello_sent;
	atomic_t hello_rcvd;

	struct xarray qrtr_tx_flow;
	struct mutex qrtr_tx_lock; /* for qrtr_tx_flow */

	struct sk_buff_head rx_queue;
	struct list_head item;

	struct kthread_worker kworker;
	struct task_struct *task;
	struct kthread_work read_data;
	struct kthread_work say_hello;

	struct wakeup_source *ws;

	struct xarray no_wake_svc; /* services that will not wake up APPS */
	void *ilc;
};

int qrtr_endpoint_register(struct qrtr_endpoint *ep, unsigned int net_id,
                           bool rt, struct qrtr_array *no_wake)
{
        return 0;
}
EXPORT_SYMBOL_GPL(qrtr_endpoint_register);
void qrtr_endpoint_unregister(struct qrtr_endpoint *ep) {}
EXPORT_SYMBOL_GPL(qrtr_endpoint_unregister);
int qrtr_endpoint_post(struct qrtr_endpoint *ep, const void *data, size_t len)
{
        return 0;
}
EXPORT_SYMBOL_GPL(qrtr_endpoint_post);
void qrtr_print_wakeup_reason(const void *data) {}
EXPORT_SYMBOL_GPL(qrtr_print_wakeup_reason);
bool qcom_glink_is_wakeup(bool reset) { return false; }
EXPORT_SYMBOL_GPL(qcom_glink_is_wakeup);
MODULE_LICENSE("GPL");
