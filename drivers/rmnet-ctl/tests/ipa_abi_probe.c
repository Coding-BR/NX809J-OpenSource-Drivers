/* SPDX-License-Identifier: GPL-2.0-only */
/* Type-only probe. Parameter names follow the IPA provider definitions.
 * These stubs have no functionality. Never load this module.
 */
#include <linux/module.h>
#include <linux/skbuff.h>

int ipa_register_ipa_ready_cb(void (*ipa_ready_cb)(void *user_data),
			      void *user_data) { return -EOPNOTSUPP; }
EXPORT_SYMBOL(ipa_register_ipa_ready_cb);

int ipa_register_rmnet_ctl_cb(
	void (*ipa_rmnet_ctl_ready_cb)(void *user_data1), void *user_data1,
	void (*ipa_rmnet_ctl_stop_cb)(void *user_data2), void *user_data2,
	void (*ipa_rmnet_ctl_rx_notify_cb)(void *user_data3, void *rx_data),
	void *user_data3) { return -EOPNOTSUPP; }
EXPORT_SYMBOL(ipa_register_rmnet_ctl_cb);

int ipa_unregister_rmnet_ctl_cb(void) { return -EOPNOTSUPP; }
EXPORT_SYMBOL(ipa_unregister_rmnet_ctl_cb);

int ipa_rmnet_ctl_xmit(struct sk_buff *skb) { return -EOPNOTSUPP; }
EXPORT_SYMBOL(ipa_rmnet_ctl_xmit);
MODULE_LICENSE("GPL");
