/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef _RMNET_CTL_IPA_DECLARATIONS_H
#define _RMNET_CTL_IPA_DECLARATIONS_H
struct sk_buff;
int ipa_rmnet_ctl_xmit(struct sk_buff *skb);
int ipa_register_ipa_ready_cb(void (*ipa_ready_cb)(void *user_data), void *user_data);
int ipa_register_rmnet_ctl_cb(
 void (*ipa_rmnet_ctl_ready_cb)(void *user_data1), void *user_data1,
 void (*ipa_rmnet_ctl_stop_cb)(void *user_data2), void *user_data2,
 void (*ipa_rmnet_ctl_rx_notify_cb)(void *user_data3, void *rx_data), void *user_data3);
int ipa_unregister_rmnet_ctl_cb(void);
#endif
