/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef IPA_LATE_ABI_H
#define IPA_LATE_ABI_H
#include <linux/ipc_logging.h>
/* Only the fields read by ipa_net are described. Offsets are from the
 * original ipanetm disassembly and require review against the ipam provider. */
struct ipa3_context {
	u8 reserved[0x8568];
	void *logbuf;
	void *logbuf_low;
};
extern struct ipa3_context *ipa3_ctx;
int ipa3_wwan_platform_driver_register(void);
void ipa3_wwan_cleanup(void);
int rndis_ipa_init_module(void);
void rndis_ipa_cleanup_module(void);
#define DRV_NAME "ipa"
#define IPA_IPC_LOGGING(buf, fmt, args...) \
	do { \
		if (buf) \
			ipc_log_string((buf), fmt, __func__, __LINE__, ## args); \
	} while (0)
#define IPADBG(fmt, args...) \
	do { \
		pr_debug(DRV_NAME " %s:%d " fmt, __func__, __LINE__, ## args); \
		if (ipa3_ctx) { \
			IPA_IPC_LOGGING(ipa3_ctx->logbuf, DRV_NAME " %s:%d " fmt, ## args); \
			IPA_IPC_LOGGING(ipa3_ctx->logbuf_low, DRV_NAME " %s:%d " fmt, ## args); \
		} \
	} while (0)
#define IPAERR(fmt, args...) \
	do { \
		pr_err(DRV_NAME " %s:%d " fmt, __func__, __LINE__, ## args); \
		if (ipa3_ctx) { \
			IPA_IPC_LOGGING(ipa3_ctx->logbuf, DRV_NAME " %s:%d " fmt, ## args); \
			IPA_IPC_LOGGING(ipa3_ctx->logbuf_low, DRV_NAME " %s:%d " fmt, ## args); \
		} \
	} while (0)
#endif
