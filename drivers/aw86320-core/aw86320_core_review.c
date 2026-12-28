// SPDX-License-Identifier: GPL-2.0-only
/*
 * Offline reconstruction of selected AW86320 routines from the NX809J ELF.
 * This diagnostic object has no driver registration or module entry point.
 * The private layout below describes only the field used by these routines.
 */
#include <linux/module.h>
#include <linux/i2c.h>
#include <linux/slab.h>
#include <linux/errno.h>
#include <linux/limits.h>
#include <linux/delay.h>
#include <linux/sched.h>
#include <linux/workqueue.h>
#include <linux/jiffies.h>

struct aw86320_context {
	u8 reserved0;
	u8 play_mode;
	u8 reserved1[0x0c - 2];
	u32 duration;
	u32 state;
	u8 reserved_state[0x1e8 - 0x14];
	struct i2c_client *client;
	u8 reserved2[0x345 - 0x1f0];
	u8 mode_2;
	u8 mode_1;
	u8 reserved3;
	u32 wave_flags_a;
	u32 wave_flags_b;
};

/* The original time-check callback uses this singleton. */
struct aw86320_context *g_aw86320;

static noinline __used int
haptic_i2c_writes(struct aw86320_context *aw, u8 reg, const void *data, u32 len)
{
	u8 *buf;
	int ret;

	/* Avoid wrapping the allocation size for an invalid request. */
	if (len == U32_MAX)
		return -EINVAL;
	buf = kmalloc((size_t)len + 1, GFP_KERNEL);
	if (!buf)
		return -ENOMEM;
	buf[0] = reg;
	memcpy(buf + 1, data, len);
	ret = i2c_transfer_buffer_flags(aw->client, buf, len + 1, 0);
	kfree(buf);
	return ret;
}

static noinline __used int
haptic_i2c_read(struct aw86320_context *aw, u8 reg, u16 *value)
{
	u8 data[2] = { 0 };
	struct i2c_msg messages[2] = {
		{ .addr = aw->client->addr, .len = 1, .buf = &reg },
		{ .addr = aw->client->addr, .flags = I2C_M_RD, .len = 2, .buf = data },
	};
	int attempt, ret = -ENXIO;

	for (attempt = 0; attempt < 5; attempt++) {
		ret = i2c_transfer(aw->client->adapter, messages, 2);
		if (ret == 2) {
			*value = ((u16)data[0] << 8) | data[1];
			break;
		}
		if (ret >= 0)
			ret = -ENXIO;
	}
	return ret;
}

static noinline __used int
haptic_i2c_write(struct aw86320_context *aw, u8 reg, u32 value)
{
	u8 data[2] = { value >> 8, value };
	int attempt, ret = -EIO;

	for (attempt = 0; attempt < 5; attempt++) {
		ret = haptic_i2c_writes(aw, reg, data, sizeof(data));
		if (ret >= 0)
			break;
	}
	return ret;
}

static noinline __used void
haptic_i2c_write_bits(struct aw86320_context *aw, u8 reg, u32 mask, u32 value)
{
	u16 old = 0;

	if (haptic_i2c_read(aw, reg, &old) < 0)
		return;
	haptic_i2c_write(aw, reg, (old & mask) | (value & ~mask));
}

static noinline __used void aw86320_misc_para_init(struct aw86320_context *aw)
{
	static const struct { u8 reg; u16 value; } init[] = {
		{ 0x00, 0xaaaa }, { 0x40, 0x7d7d }, { 0x12, 0x1108 },
		{ 0x36, 0x2825 }, { 0x42, 0x1800 }, { 0x46, 0x103a },
		{ 0x47, 0x13e5 }, { 0x48, 0x869c }, { 0x4a, 0x0805 },
		{ 0x4b, 0x8000 },
	};
	int i;

	for (i = 0; i < ARRAY_SIZE(init); i++)
		haptic_i2c_write(aw, init[i].reg, init[i].value);
}

static noinline __used void aw86320_interrupt_setup(struct aw86320_context *aw)
{
	static const u16 masks[] = { 0xfdff, 0xfeff, 0xff7f, 0xffbf, 0xffdf, 0xffef, 0xfff7 };
	int i;

	for (i = 0; i < ARRAY_SIZE(masks); i++)
		haptic_i2c_write_bits(aw, 0x05, masks[i], 0);
}

static noinline __used void aw86320_play_mode(struct aw86320_context *aw, u8 mode)
{
	if (!mode) {
		haptic_i2c_write(aw, 0x1b, 0x0e0e);
		haptic_i2c_write(aw, 0x25, 0);
		__const_udelay(0xc49c08);
	} else {
		if (aw->mode_1 == 1)
			aw->play_mode = 1;
		if (aw->mode_2 == 1)
			aw->play_mode = 2;
	}
}

static noinline __used void aw86320_play_stop(struct aw86320_context *aw)
{
	int attempt;

	aw86320_play_mode(aw, 0);
	for (attempt = 0; attempt < 100; attempt++) {
		u16 status = 0;

		haptic_i2c_read(aw, 0x14, &status);
		if (!(status & 0x0f00))
			break;
		usleep_range_state(2000, 2500, TASK_UNINTERRUPTIBLE);
	}
}

static noinline __used void aw86320_timecheck_work_handle(struct work_struct *work)
{
	struct aw86320_context *aw = g_aw86320;

	aw->state = 0;
	haptic_i2c_write(aw, 0x25, 0);
}

static noinline __used void aw86320_timecheck_work_init(struct aw86320_context *aw)
{
	struct delayed_work *delayed = (void *)((u8 *)aw + 0x2c8);
	struct work_struct *work = &delayed->work;

	/* The stock driver compares the duration as a signed integer. */
	if ((s32)aw->duration <= 0x3ff)
		return;
	cancel_delayed_work_sync(delayed);
	atomic_long_set(&work->data, 0xfffffffe00000UL);
	INIT_LIST_HEAD(&work->entry);
	work->func = aw86320_timecheck_work_handle;
	init_timer_key((struct timer_list *)((u8 *)aw + 0x2e8),
		       delayed_work_timer_fn, TIMER_IRQSAFE, NULL, NULL);
	queue_delayed_work_on(32, system_wq, delayed, __msecs_to_jiffies(aw->duration));
}

static noinline __used void aw86320_play_atsin0(u32 duration, u32 frequency, u32 level)
{
	struct aw86320_context *aw = g_aw86320;
	u32 period, control;

	duration &= 0xffff;
	frequency &= 0xffff;
	level &= 0xffff;
	if (frequency >= 0x5b || !duration || level >= 0x1f5)
		return;
	aw->state = 1;
	period = frequency * 0x35ff94 / 0x2800;
	control = duration < 0x3ff ? duration | 0x2800 : 0x2bff;
	level |= (aw->wave_flags_b << 12) | (aw->wave_flags_a << 14);
	aw86320_play_mode(aw, 1);
	if (aw->play_mode != 1)
		return;
	aw86320_play_stop(aw);
	if (aw->state != 1)
		return;
	aw86320_timecheck_work_init(aw);
	haptic_i2c_write(aw, 0x25, 0);
	haptic_i2c_write(aw, 0x23, period);
	haptic_i2c_write(aw, 0x24, level);
	haptic_i2c_write(aw, 0x25, control);
}

static noinline __used int irq_handle(int irq, void *data)
{
	u16 status = 0;

	haptic_i2c_read(data, 0x04, &status);
	return IRQ_HANDLED;
}

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Offline AW86320 I2C reconstruction review");
