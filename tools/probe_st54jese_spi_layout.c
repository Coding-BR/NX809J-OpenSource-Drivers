// SPDX-License-Identifier: GPL-2.0-only
/* Offline layout probe. Never load this object. */
#include <linux/module.h>
#include <linux/spi/spi.h>
#define OFF(t, f) const unsigned long off_##t##_##f = offsetof(struct t, f)
OFF(spi_message, transfers);
OFF(spi_message, actual_length);
OFF(spi_transfer, tx_buf);
OFF(spi_transfer, rx_buf);
OFF(spi_transfer, len);
OFF(spi_transfer, bits_per_word);
OFF(spi_transfer, delay);
OFF(spi_transfer, speed_hz);
OFF(spi_transfer, transfer_list);
const unsigned long size_transfer = sizeof(struct spi_transfer);
const unsigned long size_message = sizeof(struct spi_message);
MODULE_LICENSE("GPL");
