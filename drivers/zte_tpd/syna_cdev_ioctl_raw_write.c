// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/* Raw writes share the caller buffer and its lock with the read ioctl. */
__int64 syna_cdev_ioctl_raw_write(__int64 handle, unsigned __int64 user_buffer,
                                 __int64 user_capacity, unsigned int length)
{
	struct tcm_dev *tcm;
	struct tcm_transport_overlay *transport;
	struct mutex *buffer_mutex = (struct mutex *)&qword_31668;
	struct device *device;
	unsigned long remaining;
	u8 *data;
	int result;

	if (length > (u32)user_capacity || !length) {
		pr_err("%s: invalid length\n", __func__);
		return (u32)-EINVAL;
	}

	tcm = ((struct syna_tcm *)handle)->tcm_dev;
	mutex_lock((struct mutex *)tcm->rw_mutex);
	if ((u8)qword_31698)
		pr_err("%s: buffer already locked\n", __func__);
	mutex_lock(buffer_mutex);
	BYTE0(qword_31698)++;

	if ((u32)qword_31660 < length) {
		if (qword_31658) {
			device = syna_request_managed_device();
			if (device)
				devm_kfree(device, (void *)qword_31658);
			else
				pr_err("%s: no device for free\n", __func__);
		}
		device = syna_request_managed_device();
		data = NULL;
		if (device && (int)length > 0)
			data = devm_kmalloc(device, length, GFP_KERNEL | __GFP_ZERO);
		qword_31658 = (unsigned long)data;
		if (!data) {
			qword_31660 = 0;
			result = -243;
			goto unlock;
		}
		LODWORD(qword_31660) = length;
	}

	data = (u8 *)qword_31658;
	memset(data, 0, (u32)qword_31660);
	HIDWORD(qword_31660) = 0;
	if ((int)length < 0) {
		asm volatile("brk #0x800");
		result = -EBADE;
		goto unlock;
	}
	remaining = copy_from_user(data, (const void __user *)user_buffer, length);
	if (remaining) {
		result = -EBADE;
		goto unlock;
	}
	transport = tcm ? tcm->transport : NULL;
	if (!transport)
		result = -241;
	else if (!transport->write)
		result = -245;
	else {
		result = transport->write((struct tcm_hw_platform *)transport, data, length);
		if (result >= 0)
			result = length;
	}
unlock:
	if ((u8)qword_31698 != 1)
		pr_err("%s: unexpected buffer lock depth\n", __func__);
	BYTE0(qword_31698) = (u8)qword_31698 == 1 ? 0 : (u8)(qword_31698 - 1);
	mutex_unlock(buffer_mutex);
	mutex_unlock((struct mutex *)tcm->rw_mutex);
	return (u32)result;
}
