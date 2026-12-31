// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

extern int syna_tcm_set_up_flash_access(struct tcm_dev *, struct tcm_flash_access *,
				       unsigned int, unsigned int);

/* Erase is a hardware write. This reconstruction is tested with a mock only. */
int syna_tcm_erase_mtp_data(struct tcm_dev *tcm, unsigned int delay_ms)
{
	struct tcm_flash_access access = {};
	u32 timeout = 0, delay = 0, pages, count, command_delay;
	u8 payload[4] = {};
	u32 payload_size;
	int ret;

	if (!tcm)
		return -241;
	if (delay_ms) {
		timeout = tcm->command_delay_ms;
		delay = tcm->timing_01e8;
	}
	ret = syna_tcm_set_up_flash_access(tcm, &access, timeout, delay);
	if (ret < 0)
		goto done;
	if (!access.boot_info || !access.erase_page_size) {
		ret = -EINVAL;
		goto done;
	}
	if (access.boot_info->version <= 2)
		goto done;

	pages = access.v3_page_size / access.erase_page_size;
	/* The stock command reads byte 0x15 of the boot information. */
	count = access.boot_info->reserved_15[0];
	payload[0] = pages;
	if ((pages | count) >= 0x100) {
		payload[1] = pages >> 8;
		payload[2] = count;
		payload[3] = count >> 8;
		payload_size = 4;
	} else {
		payload[1] = count;
		payload_size = 2;
	}
	command_delay = count * timeout;
	if (!command_delay) {
		if (!tcm->transport) {
			ret = -EINVAL;
			goto done;
		}
		if (!(tcm->transport->flags & 1))
			command_delay = tcm->command_delay_ms;
	}
	if (!tcm->write_message) {
		ret = -EINVAL;
		goto done;
	}
	ret = tcm->write_message(tcm, 17, payload, payload_size, NULL, command_delay);
	if (ret >= 0)
		ret = 0;
done:
	if (tcm->firmware_mode == 11)
		syna_tcm_switch_fw_mode(tcm, 1, delay);
	/* The stock cleanup queries the managed device even with an empty buffer. */
	if (!syna_request_managed_device())
		printk(KERN_ERR "%s: no managed device\n", __func__);
	return ret;
}
