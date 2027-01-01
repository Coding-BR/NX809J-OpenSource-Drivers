// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

ssize_t tp_edge_report_limit_write(struct file *file, const char __user *buffer,
				    size_t count, loff_t *pos)
{
	struct ztp_device *dev = (struct ztp_device *)tpd_cdev;
	char text[101] = { 0 };
	char *value, *token;
	unsigned int number;
	size_t length = min_t(size_t, count, 100);
	int item, index;
	u32 distance;

	if (buffer && copy_from_user(text, buffer, length))
		return -EINVAL;
	item = get_tp_algo_item_id(text);
	if (item >= 0) {
		value = strchr(text, ':');
		if (!value)
			return length;
		value++;
		if (item == 6) {
			for (index = 0; index < 4 && (token = strsep(&value, ",")); ) {
				if (!kstrtouint(token, 10, &number))
					dev->long_press_pixels[index++] = number;
			}
		} else if (!kstrtouint(value, 10, &number)) {
			switch (item) {
			case 0: dev->algo_open = !!number; break;
			case 1: dev->edge_jitter = number; break;
			case 2: dev->jitter_timer = number; break;
			case 3:
				dev->click_pixel = number;
				dev->limit_left = dev->limit_right = number;
				dev->limit_top = dev->limit_bottom = number;
				break;
			case 4: dev->edge_enabled = !!number; break;
			case 5: dev->edge_replay_ms = number; break;
			}
		}
		return length;
	}

	if (kstrtouint_from_user(buffer, length, 10, &number) || number > 10)
		return -EINVAL;
	dev->limit_inset_enabled = number;
	if (number > 5)
		distance = ((4294968ULL * (35 * dev->max_x)) >> 32) +
			   (number + 65531) * ((33555 * (dev->max_x >> 1)) >> 22);
	else
		distance = 7 * number * dev->max_x / 1000;
	dev->limit_inset = distance;
	dev->limit_y_start = 0;
	return length;
}
