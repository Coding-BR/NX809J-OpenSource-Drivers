// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

void syna_dev_reflash_startup_work(struct work_struct *work)
{
	struct syna_tcm *tcm = container_of((void *)work, struct syna_tcm, reflash_work);
	int ret;

	wait_for_completion_timeout(&tcm->reflash_ready, 250);
	if (!(tcm->reflash_initialized & 1)) {
		printk("\0013[error] %s: Initialization not completed yet\n",
		       "syna_dev_reflash_startup_work");
		return;
	}
	pm_stay_awake(&tcm->pdev->dev);
	ret = syna_dev_do_reflash(tcm, false);
	if (ret < 0)
		goto relax;
	ret = syna_dev_set_up_app_fw(tcm);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to set up app fw after fw update\n",
		       "syna_dev_reflash_startup_work");
		goto relax;
	}
	ret = syna_dev_set_up_input_device((long)tcm);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to register input device\n",
		       "syna_dev_reflash_startup_work");
		goto relax;
	}
	printk("\0016[info ] %s: fw update success", "syna_dev_reflash_startup_work");
	syna_tpd_register_fw_class(tcm);
	ret = syna_dev_set_screen_on_fp_mode(tcm, 0);
	printk("\0016[info ] %s: set default fp gesture is %d\n",
	       "syna_dev_reflash_startup_work", ret);
	ret = syna_dev_set_tp_report_rate(tcm, tcm->default_report_rate, 0);
	printk("\0016[info ] %s: set default report_rate %d is %d\n",
	       "syna_dev_reflash_startup_work", tcm->default_report_rate, ret);
relax:
	pm_relax(&tcm->pdev->dev);
}
