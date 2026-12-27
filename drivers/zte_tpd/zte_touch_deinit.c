// SPDX-License-Identifier: GPL-2.0-only
void zte_touch_deinit(void)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;

	if (!ztp || zte_touch_deinit_ztp_release)
		return;
	zte_touch_deinit_ztp_release = 1;
	tpd_proc_deinit();
	tpd_workqueue_deinit();
	ufp_mac_exit();
	if (ztp->fw_kobj) {
		sysfs_remove_bin_file(ztp->fw_kobj, &fwimage_attr);
		kobject_put(ztp->fw_kobj);
		ztp->fw_kobj = NULL;
	}
	if (ztp->touch_pdev) {
		platform_device_unregister(ztp->touch_pdev);
		ztp->touch_pdev = NULL;
	}
	tpd_cdev = 0;
}
