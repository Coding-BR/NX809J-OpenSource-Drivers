// SPDX-License-Identifier: GPL-2.0-only
#include <linux/unaligned.h>
#include "defs.h"

/* Return the stock partition size, zero for an unused ID, or a negative error. */
int syna_tcm_check_flash_block(struct tcm_dev *tcm,
			       const struct tcm_flash_access *access,
			       const struct tcm_partition_view *part)
{
	u32 kind, expected, blocks;
	u8 version;

	if (!access || !part)
		return -241;
	/* The stock rotates the unsigned (id - 1) right by one bit. */
	kind = (u32)part->id - 1;
	kind = (kind >> 1) | (kind << 31);
	if (kind == 0)
		return part->size ? (int)part->size : -241;
	if (kind == 3)
		return (int)part->size;
	if (kind == 1) {
		u32 app_size, app_start;

		if (!part->size)
			return 0;
		if (!tcm)
			return -EINVAL;
		app_start = get_unaligned_le16(tcm->application_info.app_config_start_write_block);
		app_size = get_unaligned_le16(tcm->application_info.app_config_size);
		app_start *= access->write_block_size;
		if (!(app_start | app_size))
			return (int)part->size;
		return part->start == app_start ? (int)part->size : -241;
	}
	if (kind != 9)
		return 0;
	if (part->size <= 7)
		return -241;
	if (!access->boot_info)
		return -EINVAL;
	version = access->boot_info->version;
	if ((version | 2) != 3)
		return -241;
	blocks = get_unaligned_le16((const u8 *)access->boot_info +
				    (version == 1 ? 12 : 16));
	expected = blocks * access->write_block_size;
	return part->start == expected ? (int)part->size : -241;
}
