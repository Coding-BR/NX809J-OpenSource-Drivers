// SPDX-License-Identifier: GPL-2.0-only
#include <linux/fs.h>
#include <linux/sched.h>
#include <linux/uaccess.h>
#include <linux/wait.h>
#include "defs.h"

/* The three commands exposed by the Synaptics touch-frame misc device. */
#define SYNA_IOCTL_WAIT_FRAME       0xc0047001U
#define SYNA_IOCTL_GET_SIGNAL       0xc0047002U
#define SYNA_IOCTL_GET_FRAME_LENGTH 0xc0047003U

static long syna_ioctl_wait_frame(struct syna_tcm *tcm)
{
	wait_queue_entry_t wait;

	if (!tcm->frame_capture_enabled)
		return -EAGAIN;

	if (!tcm->frame_available) {
		memset(&wait, 0, sizeof(wait));
		init_wait_entry(&wait, 0);
		for (;;) {
			long interrupted = prepare_to_wait_event(&tcm->frame_wait,
							       &wait, TASK_INTERRUPTIBLE);

			if (tcm->frame_available) {
				finish_wait(&tcm->frame_wait, &wait);
				break;
			}
			if (interrupted)
				break;
			schedule();
		}
	}
	/* The original clears the flag and returns zero even on interruption. */
	tcm->frame_available = 0;
	return 0;
}

long syna_ioctl(struct file *file, unsigned int cmd, unsigned long arg)
{
	struct syna_tcm *tcm = file->private_data;
	u32 value;
	unsigned long remaining;

	switch (cmd) {
	case SYNA_IOCTL_WAIT_FRAME:
		return syna_ioctl_wait_frame(tcm);
	case SYNA_IOCTL_GET_SIGNAL:
		value = tcm->suspend_aux_05e0;
		break;
	case SYNA_IOCTL_GET_FRAME_LENGTH:
		value = tcm->report_frame_length;
		break;
	default:
		return -ENOTTY;
	}

	mutex_lock(&tcm->frame_mutex);
	remaining = copy_to_user((void __user *)arg, &value, sizeof(value));
	mutex_unlock(&tcm->frame_mutex);
	return remaining ? -EFAULT : 0;
}
