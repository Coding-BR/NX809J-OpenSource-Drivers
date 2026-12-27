// SPDX-License-Identifier: GPL-2.0-only
void tpd_resume_work_init(void)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;

	INIT_WORK(&ztp->resume_work, tpd_resume_work);
	INIT_WORK(&ztp->suspend_work, tpd_suspend_work);
	INIT_DELAYED_WORK(&ztp->lcd_work, ufp_report_lcd_state_work);
}
