// SPDX-License-Identifier: GPL-2.0-only
int syna_pm_resume(struct device *dev)
{
	struct syna_tcm *tcm = dev_get_drvdata(dev);

	printk(unk_36ADB, "syna_pm_resume");
	tcm->pm_resume_wait_enabled = false;
	complete(&tcm->pm_resume_completion);
	return 0;
}
