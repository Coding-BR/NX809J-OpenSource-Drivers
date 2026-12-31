// SPDX-License-Identifier: GPL-2.0-only
/* Partial RichTap command handling for offline comparison. */
#include <linux/uaccess.h>
#include <linux/workqueue.h>

static __used noinline long richtap_simple_ioctl(unsigned int cmd,
						 unsigned long arg)
{
	u32 type = RICHTAP_HAPTIC_HV;

	switch (cmd) {
	case 0x5203:
		return copy_to_user((void __user *)arg, &type, sizeof(type)) ?
			-EFAULT : 0;
	case 0x5206:
		return 0;
	case 0x5213:
		pr_info("RichTap RTP mix mode\n");
		return 0;
	default:
		return -EINVAL;
	}
}

/* Command 0x5205 takes the gain directly in the ioctl argument. */
static __used noinline long richtap_gain_ioctl(struct aw_haptic *aw_haptic,
					      unsigned long arg)
{
	aw_haptic->func->set_gain(aw_haptic, min(arg, 128UL));
	return 0;
}

/* Command 0x5212 queues the separate stop worker. */
static __used noinline long richtap_queue_stop_ioctl(struct aw_haptic *aw_haptic)
{
	if (!aw_haptic->work_queue)
		return -ENODEV;
	queue_work_on(WORK_CPU_UNBOUND, aw_haptic->work_queue,
		      &aw_haptic->richtap_stop_work);
	return 0;
}

/* Command 0x5211 returns the cached F0 value. */
static __used noinline long richtap_f0_ioctl(struct aw_haptic *aw_haptic,
					     unsigned long arg)
{
	u32 f0 = aw_haptic->f0;

	return copy_to_user((void __user *)arg, &f0, sizeof(f0)) ? -EFAULT : 0;
}
