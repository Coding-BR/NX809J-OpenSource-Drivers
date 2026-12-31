// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

extern int syna_tcm_set_up_flash_access(struct tcm_dev *, struct tcm_flash_access *,
				       unsigned int, unsigned int);
extern int syna_tcm_write_flash(struct tcm_dev *, struct tcm_flash_access *,
				unsigned int, const void *, unsigned int, unsigned int);

/* Flash writes are exercised only with a mocked transport during reconstruction. */
int syna_tcm_update_mtp_data(struct tcm_dev *tcm, char *data, unsigned int length,
			     unsigned int offset, unsigned int delay_mode)
{
	struct tcm_flash_access access = {};
	struct device *device;
	u32 timeout, delay, start, size, block;
	u8 *copy = NULL;
	int ret;

	if (!tcm || !data || !length)
		return -241;
	timeout = delay_mode ? tcm->command_delay_ms : 0;
	delay = delay_mode ? tcm->timing_01e8 : 0;
	mutex_init((struct mutex *)access.buffer.mutex);
	tcm->flash_update_flag_0388 = 1;
	ret = syna_tcm_set_up_flash_access(tcm, &access, timeout, delay);
	if (ret < 0)
		goto done;
	if (!access.boot_info) {
		ret = -EINVAL;
		goto done;
	}
	if (access.boot_info->version <= 2)
		goto done;
	block = access.write_block_size;
	if (!block || length > U32_MAX - (block - 1) ||
	    (offset && offset > U32_MAX - (block - 1))) {
		ret = -EINVAL;
		goto done;
	}
	start = offset ? ((offset + block - 1) / block) * block : 0;
	size = ((length + block - 1) / block) * block;
	if (!size || size > INT_MAX || start > U32_MAX - access.v3_page_size) {
		ret = -EINVAL;
		goto done;
	}
	device = syna_request_managed_device();
	if (!device) {
		ret = -243;
		goto done;
	}
	copy = devm_kmalloc(device, size, GFP_KERNEL | __GFP_ZERO);
	if (!copy) {
		ret = -243;
		goto done;
	}
	memcpy(copy, data, length);
	ret = syna_tcm_write_flash(tcm, &access, access.v3_page_size + start,
				   copy, size, delay_mode);
	if (ret >= 0)
		ret = size;
done:
	if (tcm->firmware_mode == 11)
		syna_tcm_switch_fw_mode(tcm, 1, delay);
	tcm->flash_update_flag_0388 = 0;
	device = syna_request_managed_device();
	if (device) {
		if (access.buffer.data)
			devm_kfree(device, access.buffer.data);
		if (copy)
			devm_kfree(device, copy);
	}
	return ret;
}
