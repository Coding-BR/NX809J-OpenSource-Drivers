// SPDX-License-Identifier: GPL-2.0-only
void ufp_report_lcd_state_delayed_work(unsigned int delay_ms)
{
	struct ztp_device *ztp = (struct ztp_device *)tpd_cdev;

	mod_delayed_work(ztp->control_queue, &ztp->lcd_work, msecs_to_jiffies(delay_ms));
}
