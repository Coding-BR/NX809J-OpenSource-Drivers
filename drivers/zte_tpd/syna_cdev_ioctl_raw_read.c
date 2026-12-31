// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/*
 * The character device shares one caller buffer with raw writes and other
 * ioctls. Its mutex occupies the 0x30 bytes beginning at qword_31668.
 * Keep the existing global storage so all callers use the same buffer.
 */
__int64 syna_cdev_ioctl_raw_read(__int64 handle, unsigned __int64 user_buffer,
                                __int64 user_capacity, unsigned int length)
{
	struct tcm_dev *tcm;
	struct tcm_transport_overlay *transport;
	struct mutex *buffer_mutex = (struct mutex *)&qword_31668;
	struct device *device;
	u8 *data;
	int result;

	if (length > (u32)user_capacity) {
		pr_err("%s: invalid length\n", __func__);
		return (u32)-EINVAL;
	}
	if (!length) {
		pr_err("%s: zero length\n", __func__);
		return 0;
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
	transport = tcm ? tcm->transport : NULL;
	if (!transport) {
		result = -241;
		goto unlock;
	}
	if (!transport->read) {
		result = -245;
		goto unlock;
	}
	result = transport->read((struct tcm_hw_platform *)transport, data, length);
	if (result >= 0)
		result = copy_to_user((void __user *)user_buffer, data, length) ?
			 -EBADE : (int)length;
unlock:
	if ((u8)qword_31698 != 1)
		pr_err("%s: unexpected buffer lock depth\n", __func__);
	BYTE0(qword_31698) = (u8)qword_31698 == 1 ? 0 : (u8)(qword_31698 - 1);
	mutex_unlock(buffer_mutex);
	mutex_unlock((struct mutex *)tcm->rw_mutex);
	return (u32)result;
}
