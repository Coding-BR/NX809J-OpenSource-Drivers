// SPDX-License-Identifier: GPL-2.0-only
void tpd_resume_work_deinit(void)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;

	cancel_work_sync(&ztp->resume_work);
	cancel_work_sync(&ztp->suspend_work);
	cancel_delayed_work_sync(&ztp->lcd_work);
}
