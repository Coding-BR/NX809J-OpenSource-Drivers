// SPDX-License-Identifier: GPL-2.0-only
#include <linux/overflow.h>
#include "defs.h"

static unsigned int transfer_count;

/* Called under the SPI bus mutex. Buffers belong to the SPI device. */
int syna_spi_alloc_mem(unsigned int count, unsigned int length)
{
	struct device *dev;
	struct spi_transfer *transfers;
	void *rx, *tx;

	if (!syna_spi_hw_if.spi || !count || !length)
		return -EINVAL;
	dev = &syna_spi_hw_if.spi->dev;
	if (count > transfer_count) {
		transfers = devm_kcalloc(dev, count, sizeof(*transfers), GFP_KERNEL);
		if (!transfers)
			return -ENOMEM;
		if (xfer)
			devm_kfree(dev, xfer);
		xfer = transfers;
		transfer_count = count;
	} else {
		memset(xfer, 0, array_size(count, sizeof(*transfers)));
	}
	if (buf_size >= 0 && (unsigned int)buf_size >= length && rx_buf && tx_buf)
		return 0;
	rx = devm_kmalloc(dev, length, GFP_KERNEL);
	if (!rx)
		return -ENOMEM;
	tx = devm_kmalloc(dev, length, GFP_KERNEL);
	if (!tx) {
		devm_kfree(dev, rx);
		return -ENOMEM;
	}
	if (rx_buf)
		devm_kfree(dev, rx_buf);
	if (tx_buf)
		devm_kfree(dev, tx_buf);
	rx_buf = rx;
	tx_buf = tx;
	buf_size = length;
	return 0;
}

void syna_spi_free_mem(void)
{
	struct device *dev;

	if (syna_spi_hw_if.spi) {
		dev = &syna_spi_hw_if.spi->dev;
		if (xfer)
			devm_kfree(dev, xfer);
		if (rx_buf)
			devm_kfree(dev, rx_buf);
		if (tx_buf)
			devm_kfree(dev, tx_buf);
	}
	xfer = rx_buf = tx_buf = NULL;
	buf_size = 0;
	transfer_count = 0;
}
