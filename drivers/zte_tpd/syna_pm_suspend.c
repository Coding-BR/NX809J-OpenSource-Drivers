// SPDX-License-Identifier: GPL-2.0-only
int syna_pm_suspend(struct device *dev)
{
	struct syna_tcm *tcm = dev_get_drvdata(dev);

	printk(unk_32FD5, "syna_pm_suspend");
	tcm->pm_resume_wait_enabled = true;
	reinit_completion(&tcm->pm_resume_completion);
	return 0;
}
