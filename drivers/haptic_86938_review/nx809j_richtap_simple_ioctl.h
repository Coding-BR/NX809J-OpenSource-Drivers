// SPDX-License-Identifier: GPL-2.0-only
/* Partial RichTap command handling for offline comparison. */
#include <linux/uaccess.h>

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
