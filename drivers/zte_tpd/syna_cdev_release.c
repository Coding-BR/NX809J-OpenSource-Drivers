// SPDX-License-Identifier: GPL-2.0-only
#include <linux/fs.h>
#include "syna_cdev_state.h"

int syna_cdev_release(struct inode *inode, struct file *filp)
{
	struct syna_cdev_state_view *state = syna_cdev_state();
	struct tcm_dev *tcm;
	u32 write_size, read_size;

	if (!state || !state->tcm)
		return 0;
	tcm = state->tcm;
	if ((s32)state->open_count <= 0) {
		printk("\0013[error] %s: Device is not open\n", "syna_cdev_release");
		return 0;
	}

	mutex_lock((struct mutex *)&qword_316A0);
	state->open_count--;
	mutex_lock((struct mutex *)&qword_316D0);
	syna_cdev_clear_reports(state);
	mutex_unlock((struct mutex *)&qword_316D0);
	syna_tcm_clear_data_duplicator(tcm);
	mutex_unlock((struct mutex *)&qword_316A0);

	qword_31700 = 0;
	qword_31708 &= 0xffffffff00000000ULL;
	write_size = qword_31708 >> 32;
	read_size = (u32)qword_31710;
	if (tcm->max_write_size != write_size)
		tcm->max_write_size = write_size;
	if (tcm->max_read_size != read_size)
		tcm->max_read_size = read_size;
	return 0;
}
