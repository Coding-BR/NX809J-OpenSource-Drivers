/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef ICNSS2_COMPAT_H
#define ICNSS2_COMPAT_H

/* Declarations from the public Qualcomm remoteproc header.
 * The local kernel header lacks these early SSR declarations.
 */
#include <linux/stddef.h>
#include "include/linux/soc/qcom/qmi.h"

/* Offsets observed in the stock qmi_helpers provider. */
static_assert(offsetof(struct qmi_txn, result) == 0x30);
static_assert(offsetof(struct qmi_txn, ei) == 0x38);
static_assert(offsetof(struct qmi_txn, dest) == 0x40);
static_assert(offsetof(struct qmi_handle, txns) == 0xe0);
static_assert(offsetof(struct qmi_handle, txn_lock) == 0xf8);

struct notifier_block;
extern void *qcom_register_early_ssr_notifier(const char *name,
                                              struct notifier_block *nb);
extern int qcom_unregister_early_ssr_notifier(void *notify,
                                              struct notifier_block *nb);
#endif
