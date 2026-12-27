// SPDX-License-Identifier: GPL-2.0-only
/*
 * NX809J reconstruction based on the Qualcomm msm_show_epoch driver.
 * Copyright (c) 2021, The Linux Foundation. All rights reserved.
 * Copyright (c) 2022 Qualcomm Innovation Center, Inc. All rights reserved.
 */
#ifdef MSM_SHOW_EPOCH_HOST_TEST
#include "tests/host_stubs.h"
#else
#include <linux/module.h>
#include <trace/hooks/epoch.h>
#endif

static void msm_show_suspend_epoch_val(void *data, u64 ns, u64 cycles)
{
	(void)data;
	pr_info("suspend ns:%17llu      suspend cycles:%17llu\n",
		(unsigned long long)ns, (unsigned long long)cycles);
}

static void msm_show_resume_epoch_val(void *data, u64 cycles)
{
	(void)data;
	pr_info("resume cycles:%17llu\n", (unsigned long long)cycles);
}

static int __init msm_show_epoch_init(void)
{
	int ret;

	ret = register_trace_android_vh_show_suspend_epoch_val(
		msm_show_suspend_epoch_val, NULL);
	if (ret) {
		pr_err("msm_show_epoch: suspend hook registration failed: %d\n", ret);
		return ret;
	}

	ret = register_trace_android_vh_show_resume_epoch_val(
		msm_show_resume_epoch_val, NULL);
	if (ret) {
		/*
		 * The stock module is permanent. A registered callback must not
		 * point into freed module text if initialization fails. Keep the
		 * module resident and report the incomplete registration.
		 */
		pr_err("msm_show_epoch: resume hook registration failed: %d; suspend hook remains active\n",
		       ret);
	}
	return 0;
}

module_init(msm_show_epoch_init);
/* No module_exit. The registered callbacks must remain resident. */
MODULE_LICENSE("GPL");
MODULE_AUTHOR("Coding-BR");
MODULE_DESCRIPTION("Qualcomm Technologies, Inc. show epoch values driver");
MODULE_VERSION("coding-br-show-epoch-1");
