// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/*
 * The stock transport uses a single transfer when byte delay is zero and
 * one transfer per byte otherwise. The buffers are shared under bus_mutex.
 */
int syna_spi_transfer(struct tcm_hw_platform *platform, u8 *data,
		      unsigned int length, bool read)
{
	struct syna_hw_interface *hw;
	struct spi_transfer *transfers;
	struct spi_message message;
	unsigned int count, i;
	int ret;

	if (!platform || !(hw = platform->owner) || !hw->spi)
		return -ENXIO;
	if (!data || !length || (u16)length == 0xffff)
		return -EINVAL;

	mutex_lock(&hw->bus_mutex);
	count = hw->spi_byte_delay_us ? length : 1;
	ret = syna_spi_alloc_mem(count, length);
	if (ret)
		goto unlock;

	if (read)
		memset(tx_buf, 0xff, hw->spi_byte_delay_us ? 1 : length);
	else
		memcpy(tx_buf, data, length);

	spi_message_init(&message);
	transfers = xfer;
	for (i = 0; i < count; i++) {
		struct spi_transfer *t = &transfers[i];

		t->len = hw->spi_byte_delay_us ? 1 : length;
		t->tx_buf = (u8 *)tx_buf + (read ? 0 : i);
		if (read)
			t->rx_buf = (u8 *)rx_buf + i;
		spi_message_add_tail(t, &message);
	}
	ret = spi_sync(hw->spi, &message);
	if (!ret) {
		if (read)
			memcpy(data, rx_buf, length);
		ret = length;
	}
unlock:
	mutex_unlock(&hw->bus_mutex);
	return ret;
}
