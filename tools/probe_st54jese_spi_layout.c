// SPDX-License-Identifier: GPL-2.0-only
/* Offline layout probe. Never load this object. */
#include <linux/module.h>
#include <linux/spi/spi.h>
#include <linux/spi/spidev.h>
#include <linux/fs.h>
#define OFF(t, f) const unsigned long off_##t##_##f = offsetof(struct t, f)
OFF(file, private_data);
OFF(inode, i_rdev);
OFF(device, driver_data);
OFF(spi_device, dev);
OFF(spi_device, cs_setup);
OFF(spi_delay, unit);
OFF(spi_device, mode);
OFF(spi_device, bits_per_word);
OFF(spi_device, max_speed_hz);
const unsigned long cmd_rd_mode = SPI_IOC_RD_MODE;
const unsigned long cmd_wr_mode = SPI_IOC_WR_MODE;
const unsigned long cmd_rd_lsb = SPI_IOC_RD_LSB_FIRST;
const unsigned long cmd_wr_lsb = SPI_IOC_WR_LSB_FIRST;
const unsigned long cmd_rd_bits = SPI_IOC_RD_BITS_PER_WORD;
const unsigned long cmd_wr_bits = SPI_IOC_WR_BITS_PER_WORD;
const unsigned long cmd_rd_speed = SPI_IOC_RD_MAX_SPEED_HZ;
const unsigned long cmd_wr_speed = SPI_IOC_WR_MAX_SPEED_HZ;
const unsigned long cmd_rd_mode32 = SPI_IOC_RD_MODE32;
const unsigned long cmd_wr_mode32 = SPI_IOC_WR_MODE32;
const unsigned long cmd_rd_power = _IOR(SPI_IOC_MAGIC, 99, __u32);
const unsigned long cmd_wr_power = _IOW(SPI_IOC_MAGIC, 99, __u32);
const unsigned long cmd_pulse = _IO(SPI_IOC_MAGIC, 98);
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
