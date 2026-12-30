// SPDX-License-Identifier: GPL-2.0-only
static void ufs_qcom_resume_complete(struct device *dev)
{
	if (!is_bootdevice_ufs) {
		dev_info(dev, "UFS is not boot dev.\n");
		return;
	}

	return ufshcd_resume_complete(dev);
}
