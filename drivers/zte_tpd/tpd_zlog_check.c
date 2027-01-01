/* SPDX-License-Identifier: GPL-2.0-only */

int tpd_zlog_check(zlog_error_no error_no)
{
	struct ztp_device *cdev = tpd_zlog_device();
	unsigned int index = (unsigned int)error_no;
	unsigned int elapsed;

	if (!cdev || index >= TP_ZLOG_ERROR_MAX)
		return -EINVAL;

	if (cdev->zlog_item.count[index]) {
		elapsed = jiffies_to_msecs(jiffies - cdev->zlog_item.timer[index]);
		if (elapsed < 60000) {
			elapsed = jiffies_to_msecs(jiffies - cdev->zlog_item.timer[index]);
			printk("\0015tpd_zlog: zlog error repeated notify, timer:%d, no:%d",
			       elapsed, error_no);
			cdev->zlog_item.count[index]++;
			return -EIO;
		}
	}
	cdev->zlog_item.count[index]++;
	return 0;
}
