// SPDX-License-Identifier: GPL-2.0-only
/*
 * Offline reconstruction of the NX809J ST21NFC ping routine.
 * This diagnostic view contains only the fields accessed by that routine.
 * It is not a complete device structure and must not bind to hardware.
 */
#include <linux/delay.h>
#include <linux/gpio/consumer.h>
#include <linux/i2c.h>
#include <linux/module.h>
#include <linux/stddef.h>

#define ST21NFC_PING_BUFFER_SIZE 260
#define ST21NFC_IDLE_CHARACTER 0x7e

struct st21nfc_ping_view {
	u8 reserved0[0xa8];
	struct i2c_client *client;
	u8 reserved1[0x100 - 0xb0];
	u8 buffer[ST21NFC_PING_BUFFER_SIZE];
	u8 reserved2[0x211 - 0x204];
	bool device_open;
	u8 reserved3[0x3b0 - 0x212];
	struct gpio_desc *irq;
	struct gpio_desc *reset;
};

static_assert(offsetof(struct st21nfc_ping_view, client) == 0xa8);
static_assert(offsetof(struct st21nfc_ping_view, buffer) == 0x100);
static_assert(offsetof(struct st21nfc_ping_view, device_open) == 0x211);
static_assert(offsetof(struct st21nfc_ping_view, irq) == 0x3b0);
static_assert(offsetof(struct st21nfc_ping_view, reset) == 0x3b8);

static noinline __used int st21nfc_ping(struct st21nfc_ping_view *dev)
{
	int attempts, ret = -ENODEV;

	if (dev->device_open)
		return -EBUSY;

	i2c_master_recv(dev->client, dev->buffer, 1);
	gpiod_set_value(dev->reset, 0);
	msleep(20);
	gpiod_set_value(dev->reset, 1);
	usleep_range(10000, 11000);
	gpiod_set_value(dev->reset, 0);
	msleep(20);
	gpiod_set_value(dev->reset, 1);
	msleep(10);

	for (attempts = 0; attempts < 4; attempts++) {
		int received;
		u8 length;

		if (!gpiod_get_value(dev->irq))
			return ret;
		received = i2c_master_recv(dev->client, dev->buffer, 3);
		if (received != 3)
			continue;

		if (dev->buffer[0] == ST21NFC_IDLE_CHARACTER) {
			if (dev->buffer[1] == ST21NFC_IDLE_CHARACTER) {
				if (dev->buffer[2] == ST21NFC_IDLE_CHARACTER)
					return ret;
				dev->buffer[0] = dev->buffer[2];
				if (i2c_master_recv(dev->client, dev->buffer + 1, 2) != 2)
					return ret;
			} else {
				dev->buffer[0] = dev->buffer[1];
				dev->buffer[1] = dev->buffer[2];
				if (i2c_master_recv(dev->client, dev->buffer + 2, 1) != 1)
					return ret;
			}
		}
		length = dev->buffer[2];
		if (i2c_master_recv(dev->client, dev->buffer + 3, length) != length)
			return ret;
		if (dev->buffer[0] == 0x60 && !dev->buffer[1])
			ret = 0;
		msleep(5);
	}
	return ret;
}

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Offline ST54J NFC ping review object");
