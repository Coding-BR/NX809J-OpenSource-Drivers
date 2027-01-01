// SPDX-License-Identifier: GPL-2.0-only
#include <linux/fs.h>
#include <linux/list.h>
#include <linux/platform_device.h>
#include <linux/slab.h>
#include "syna_cdev_state.h"

int syna_cdev_open(struct inode *inode, struct file *filp)
{
	struct syna_cdev_state_view *state;
	struct tcm_dev *tcm;

	state = syna_cdev_state();
	if (!state || !state->tcm)
		return -ENODEV;
	tcm = state->tcm;

	mutex_lock((struct mutex *)&qword_316A0);
	if (state->open_count) {
		printk("\0013[error] %s: Already opened, count %u\n",
		       "syna_cdev_open", state->open_count);
		state->open_count++;
	} else {
		state->open_count = 1;
	}
	qword_31700 = 0;
	qword_31708 = (u64)tcm->max_write_size << 32;
	qword_31710 = (qword_31710 & 0xffffffff00000000ULL) | tcm->max_read_size;
	tcm->predict_reading_enabled = 0;
	state->open_flag_0584 = 0;

	mutex_lock((struct mutex *)&qword_316D0);
	syna_cdev_clear_reports(state);
	mutex_unlock((struct mutex *)&qword_316D0);
	syna_tcm_clear_data_duplicator(tcm);
	mutex_unlock((struct mutex *)&qword_316A0);
	return 0;
}
