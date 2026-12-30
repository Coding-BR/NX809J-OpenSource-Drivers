// SPDX-License-Identifier: GPL-2.0-only
static int ufs_qcom_suspend_prepare(struct device *dev)
{
	if (!is_bootdevice_ufs) {
		dev_info(dev, "UFS is not boot dev.\n");
		return 0;
	}

	return ufshcd_suspend_prepare(dev);
}
