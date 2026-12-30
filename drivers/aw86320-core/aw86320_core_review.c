// SPDX-License-Identifier: GPL-2.0-only
/*
 * Offline reconstruction of AW86320 routines from the NX809J ELF.
 * Hardware behavior and target-kernel compatibility remain unverified.
 * Private field offsets are inferred from the stock ARM64 module.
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
#include <linux/fs.h>
#include <linux/uaccess.h>
#include <linux/firmware.h>
#include <linux/unaligned.h>
#include <linux/mutex.h>
#include <linux/gpio.h>
#include <linux/gpio/consumer.h>
#include <linux/proc_fs.h>
#include <linux/of_gpio.h>
#include <linux/interrupt.h>

struct aw86320_context {
	u8 ready;
	u8 play_mode;
	u16 chip_id;
	s32 irq;
	u32 speed;
	u32 duration;
	u32 state;
	u16 level;
	u16 reserved_level;
	s32 gpio;
	u8 reserved_state[0x1e0 - 0x1c];
	struct device *dev;
	struct i2c_client *client;
	u8 reserved2[0x334 - 0x1f0];
	u32 checksum;
	u16 base_address;
	u8 reserved3[0x345 - 0x33a];
	u8 mode_2;
	u8 mode_1;
	u8 reserved4;
	u32 wave_flags_a;
	u32 wave_flags_b;
	u16 header_fields[4];
	u8 header_count;
	u8 reserved5;
	u8 header_extra[9];
};

/* The original time-check callback uses this singleton. */
struct aw86320_context *g_aw86320;
static char g_chip_id[32] = "-1";
static struct proc_dir_entry *micro_pump_proc_entry;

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

/*
 * Firmware parsing and RAM verification. Bounds are checked before touching
 * the device. The stock binary can trap on oversized images.
 */
static noinline __used void ram_load(const struct firmware *fw, void *context)
{
	struct aw86320_context *aw = context;
	const u8 *data;
	u32 expected, checksum = 0, *container;
	u16 length;
	u8 count, reg = 0x20, readback[700] = {};
	size_t offset, i;
	struct i2c_msg messages[2];
	struct mutex *lock = (void *)((u8 *)aw + 0x1f0);

	if (!fw || !fw->data || fw->size < 0x15)
		goto release;
	data = fw->data;
	count = data[12];
	offset = 0x15 + count;
	if (count > 9 || offset > fw->size)
		goto release;
	expected = get_unaligned_le32(data);
	for (i = offset; i < fw->size; i++)
		checksum += data[i];
	if (checksum != expected)
		goto release;
	aw->checksum = checksum;
	for (i = 0; i < 4; i++)
		aw->header_fields[i] = get_unaligned_le16(data + 4 + 2 * i);
	aw->header_count = count;
	if (count)
		memcpy(aw->header_extra, data + 13, count);
	length = aw->header_fields[3];
	if (length > sizeof(readback) || length > fw->size - offset)
		goto release;
	container = kmalloc(sizeof(*container) + length, GFP_KERNEL);
	if (!container)
		goto release;
	*container = length;
	memcpy(container + 1, data + offset, length);
	release_firmware(fw);

	mutex_lock(lock);
	haptic_i2c_write_bits(aw, 0x11, 0xffef, 0x10);
	usleep_range(1000, 1050);
	aw->base_address = aw->header_fields[0];
	haptic_i2c_write_bits(aw, 0x17, 0xfc00, aw->base_address & 0x3ff);
	haptic_i2c_write(aw, 0x18, aw->header_fields[2]);
	haptic_i2c_write(aw, 0x19, aw->header_fields[1]);
	haptic_i2c_writes(aw, 0x20, container + 1, length);
	__const_udelay(0x147aeb8);
	haptic_i2c_write(aw, 0x1f, 0x200);
	messages[0] = (struct i2c_msg) {
		.addr = aw->client->addr, .len = 1, .buf = &reg,
	};
	messages[1] = (struct i2c_msg) {
		.addr = aw->client->addr, .flags = I2C_M_RD,
		.len = length, .buf = readback,
	};
	i2c_transfer(aw->client->adapter, messages, 2);
	checksum = 0;
	for (i = 0; i < length; i++)
		checksum += readback[i];
	haptic_i2c_write_bits(aw, 0x11, 0xffef, 0);
	mutex_unlock(lock);
	if (aw->checksum == checksum)
		aw->ready = 1;
	kfree(container);
	return;

release:
	release_firmware(fw);
}

static noinline __used void ram_work_routine(struct work_struct *work)
{
	struct aw86320_context *aw = (void *)((u8 *)work - 0x260);

	aw->ready = 0;
	request_firmware_nowait(THIS_MODULE, true, "micop_ram.bin", aw->dev,
			       GFP_KERNEL, aw, ram_load);
}

static noinline __used void ram_work_init(struct aw86320_context *aw)
{
	struct delayed_work *delayed = (void *)((u8 *)aw + 0x260);
	struct work_struct *work = &delayed->work;

	atomic_long_set(&work->data, 0xfffffffe00000UL);
	INIT_LIST_HEAD(&work->entry);
	work->func = ram_work_routine;
	init_timer_key((struct timer_list *)((u8 *)aw + 0x280),
		       delayed_work_timer_fn, TIMER_IRQSAFE, NULL, NULL);
	queue_delayed_work_on(32, system_wq, delayed, 2000);
}

static noinline __used void enableMicroPump(struct aw86320_context *aw, int enable)
{
	if (!enable) {
		aw->state = 0;
		aw86320_play_mode(aw, 0);
		if (aw->gpio >= 0)
			gpiod_direction_output_raw(gpio_to_desc(aw->gpio), 0);
		return;
	}
	if (aw->gpio >= 0)
		gpiod_direction_output_raw(gpio_to_desc(aw->gpio), 1);
	aw86320_misc_para_init(aw);
	haptic_i2c_write_bits(aw, 1, 0xffcf, 0x10);
	aw86320_play_mode(aw, 0);
	aw86320_interrupt_setup(aw);
	ram_work_init(aw);
	aw86320_play_atsin0(aw->duration, aw->speed, aw->level);
}

static noinline __used irqreturn_t irq_handle(int irq, void *data)
{
	u16 status = 0;

	haptic_i2c_read(data, 0x04, &status);
	return IRQ_HANDLED;
}

static noinline __used int aw_i2c_suspend(struct device *dev)
{
	aw86320_play_stop(dev_get_drvdata(dev));
	return 0;
}

static noinline __used int aw_i2c_resume(struct device *dev)
{
	return 0;
}

static noinline __used void aw_shutdown(struct i2c_client *client)
{
	/* The stock implementation only logs. */
}

static ssize_t aw86320_show_value(char __user *buf, size_t count, loff_t *pos, u32 value)
{
	char text[30] = {};
	int length;

	if (*pos)
		return 0;
	length = snprintf(text, sizeof(text), "%u\n", value);
	return simple_read_from_buffer(buf, count, pos, text, length);
}

static noinline __used ssize_t duration_show(struct file *file, char __user *buf,
					    size_t count, loff_t *pos)
{
	return aw86320_show_value(buf, count, pos, g_aw86320->duration);
}

static noinline __used ssize_t enable_show(struct file *file, char __user *buf,
					  size_t count, loff_t *pos)
{
	return aw86320_show_value(buf, count, pos, g_aw86320->state);
}

static noinline __used ssize_t freq_show(struct file *file, char __user *buf,
					size_t count, loff_t *pos)
{
	return aw86320_show_value(buf, count, pos, g_aw86320->level);
}

static noinline __used ssize_t speed_show(struct file *file, char __user *buf,
					 size_t count, loff_t *pos)
{
	return aw86320_show_value(buf, count, pos, g_aw86320->speed);
}

static int aw86320_copy_input(char *text, const char __user *buf, size_t count)
{
	if (copy_from_user(text, buf, count))
		return -EFAULT;
	return 0;
}

static void aw86320_restart_if_active(struct aw86320_context *aw)
{
	if ((s32)aw->state > 0)
		aw86320_play_atsin0(aw->duration, aw->speed, aw->level);
}

static noinline __used ssize_t enable_store(struct file *file, const char __user *buf,
					  size_t count, loff_t *pos)
{
	char text[10] = {};
	u32 value;

	count = min(count, (size_t)9);
	if (aw86320_copy_input(text, buf, count) || kstrtouint(text, 0, &value))
		return -EINVAL;
	enableMicroPump(g_aw86320, !!value);
	return count;
}

static noinline __used ssize_t ram_update_store(struct file *file, const char __user *buf,
					      size_t count, loff_t *pos)
{
	char text[10] = {};
	u32 value;
	struct aw86320_context *aw = g_aw86320;

	count = min(count, (size_t)9);
	if (aw86320_copy_input(text, buf, count) || kstrtouint(text, 0, &value))
		return -EINVAL;
	if (value) {
		aw->ready = 0;
		request_firmware_nowait(THIS_MODULE, true, "micop_ram.bin", aw->dev,
				       GFP_KERNEL, aw, ram_load);
	}
	return count;
}

static noinline __used ssize_t duration_store(struct file *file, const char __user *buf,
					    size_t count, loff_t *pos)
{
	char text[10] = {};
	u32 value;

	count = min(count, (size_t)9);
	if (aw86320_copy_input(text, buf, count) || kstrtouint(text, 0, &value))
		return -EINVAL;
	g_aw86320->duration = min(value, 0x3ffU);
	aw86320_restart_if_active(g_aw86320);
	return count;
}

static noinline __used ssize_t freq_store(struct file *file, const char __user *buf,
					  size_t count, loff_t *pos)
{
	char text[10] = {};
	u32 value;

	count = min(count, (size_t)9);
	if (aw86320_copy_input(text, buf, count) || kstrtouint(text, 0, &value))
		return -EINVAL;
	g_aw86320->level = min(value, 500U);
	aw86320_restart_if_active(g_aw86320);
	return count;
}

static noinline __used ssize_t speed_store(struct file *file, const char __user *buf,
					  size_t count, loff_t *pos)
{
	char text[10] = {};
	u32 value;

	count = min(count, (size_t)9);
	if (aw86320_copy_input(text, buf, count))
		return -EINVAL;
	if (!strcmp(text, "high\n"))
		value = 80;
	else if (!strcmp(text, "mid\n"))
		value = 70;
	else if (!strcmp(text, "low\n"))
		value = 60;
	else if (kstrtouint(text, 0, &value))
		return -EINVAL;
	g_aw86320->speed = min(value, 90U);
	aw86320_restart_if_active(g_aw86320);
	return count;
}

static noinline __used ssize_t reg_show(struct file *file, char __user *buf,
					 size_t count, loff_t *pos)
{
	char text[0x514] = {};
	size_t used = 0;
	u16 value = 0;
	int reg;

	if (*pos)
		return 0;
	for (reg = 0; reg < 0x39; reg++) {
		haptic_i2c_read(g_aw86320, reg, &value);
		used += snprintf(text + used, sizeof(text) - used,
				 "reg:0x%02x=0x%04x\n", reg, value);
	}
	return simple_read_from_buffer(buf, count, pos, text, used);
}

static noinline __used ssize_t reg_store(struct file *file, const char __user *buf,
					   size_t count, loff_t *pos)
{
	char text[16] = {};
	u32 reg, value;

	count = min(count, (size_t)14);
	if (aw86320_copy_input(text, buf, count))
		return -EINVAL;
	if (sscanf(text, "%x %x", &reg, &value) == 2)
		haptic_i2c_write(g_aw86320, reg, value);
	return count;
}

static noinline __used ssize_t get_ic_id(struct file *file, char __user *buf,
					 size_t count, loff_t *pos)
{
	if (*pos)
		return 0;
	return simple_read_from_buffer(buf, count, pos, g_chip_id,
				       strnlen(g_chip_id, sizeof(g_chip_id)));
}

static const struct proc_ops proc_ops_icid = { .proc_read = get_ic_id };
static const struct proc_ops proc_ops_enable = {
	.proc_read = enable_show, .proc_write = enable_store,
};
static const struct proc_ops proc_ops_speed = {
	.proc_read = speed_show, .proc_write = speed_store,
};
static const struct proc_ops proc_ops_freq = {
	.proc_read = freq_show, .proc_write = freq_store,
};
static const struct proc_ops proc_ops_reg = {
	.proc_read = reg_show, .proc_write = reg_store,
};
static const struct proc_ops proc_ops_update = { .proc_write = ram_update_store };
static const struct proc_ops proc_ops_duration = {
	.proc_read = duration_show, .proc_write = duration_store,
};

static noinline __used void create_pump_proc_entry(void)
{
	static const struct {
		const char *name;
		umode_t mode;
		const struct proc_ops *ops;
	} entries[] = {
		{ "icid", 0664, &proc_ops_icid },
		{ "enable", 0664, &proc_ops_enable },
		{ "speed", 0664, &proc_ops_speed },
		{ "freq", 0664, &proc_ops_freq },
		{ "reg", 0222, &proc_ops_reg },
		{ "update", 0222, &proc_ops_update },
		{ "time", 0222, &proc_ops_duration },
	};
	int i;

	micro_pump_proc_entry = proc_mkdir("driver/micropump", NULL);
	if (!micro_pump_proc_entry)
		return;
	for (i = 0; i < ARRAY_SIZE(entries); i++)
		proc_create(entries[i].name, entries[i].mode, micro_pump_proc_entry,
			    entries[i].ops);
}

static noinline __used void aw_remove(struct i2c_client *client)
{
	static const char * const entries[] = {
		"enable", "speed", "freq", "reg", "update", "time",
	};
	struct aw86320_context *aw = i2c_get_clientdata(client);
	int i;

	for (i = 0; i < ARRAY_SIZE(entries); i++)
		remove_proc_entry(entries[i], micro_pump_proc_entry);
	remove_proc_entry("driver/micropump", NULL);
	cancel_delayed_work_sync((void *)((u8 *)aw + 0x260));
	cancel_delayed_work_sync((void *)((u8 *)aw + 0x2c8));
}

static noinline __used int aw_i2c_probe(struct i2c_client *client)
{
	struct device *dev = &client->dev;
	struct device_node *node = dev->of_node;
	struct aw86320_context *aw;
	u16 chip = 0;
	int ret, gpio;

	if (!i2c_check_functionality(client->adapter, I2C_FUNC_I2C))
		return -EIO;
	aw = devm_kzalloc(dev, 0x378, GFP_KERNEL);
	if (!aw)
		return -ENOMEM;
	aw->dev = dev;
	aw->client = client;
	i2c_set_clientdata(client, aw);
	gpio = of_get_named_gpio(node, "power-en", 0);
	aw->gpio = gpio;
	if (gpio < 0) {
		aw->gpio = -EINVAL;
		return -EPROBE_DEFER;
	}
	ret = gpio_request(gpio, "awp86320_power_en");
	if (ret < 0) {
		aw->gpio = -EINVAL;
		return ret;
	}
	gpiod_direction_output_raw(gpio_to_desc(gpio), 1);
	aw->irq = of_get_named_gpio(node, "irq-gpio", 0);
	if (aw->irq < 0) {
		aw->irq = -EINVAL;
		gpio_free(gpio);
		aw->gpio = -EINVAL;
		return -EPROBE_DEFER;
	}
	aw->speed = 80;
	aw->duration = 1023;
	aw->level = 450;
	aw->mode_2 = !!of_find_property(node, "is_fifo_method_play", NULL);
	aw->mode_1 = !!of_find_property(node, "is_reg_method_play", NULL);
	of_property_read_u32(node, "atsin0_polor", &aw->wave_flags_a);
	of_property_read_u32(node, "atsin0_phase", &aw->wave_flags_b);
	/* Stock logs an IRQ registration failure and continues probing. */
	ret = devm_request_threaded_irq(dev, client->irq, NULL, irq_handle, 0x2002,
				  "aw86320", aw);
	haptic_i2c_write(aw, 0, 0xaaaa);
	usleep_range(3000, 3500);
	ret = haptic_i2c_read(aw, 0, &chip);
	if (chip != 0x6027) {
		usleep_range(2000, 2500);
		ret = -EINVAL;
		goto power_off;
	}
	aw->chip_id = chip;
	memcpy(g_chip_id, "aw86320", 8);
	if (ret < 0)
		goto power_off;
	g_aw86320 = aw;
	create_pump_proc_entry();
	mutex_init((struct mutex *)((u8 *)aw + 0x1f0));
	aw86320_misc_para_init(aw);
	haptic_i2c_write_bits(aw, 1, 0xffcf, 0x10);
	aw86320_play_mode(aw, 0);
	aw86320_interrupt_setup(aw);
	ram_work_init(aw);
	enableMicroPump(aw, 0);
	return 0;

power_off:
	gpiod_direction_output_raw(gpio_to_desc(gpio), 0);
	gpio_free(gpio);
	aw->gpio = -EINVAL;
	return ret;
}

static const struct dev_pm_ops aw_pm_ops = {
	SET_SYSTEM_SLEEP_PM_OPS(aw_i2c_suspend, aw_i2c_resume)
};
static const struct i2c_device_id aw_i2c_id[] = {
	{ "aw86320", 0 }, { }
};
MODULE_DEVICE_TABLE(i2c, aw_i2c_id);
static struct i2c_driver aw_i2c_driver = {
	.driver = { .name = "aw86320", .pm = &aw_pm_ops },
	.probe = aw_i2c_probe,
	.remove = aw_remove,
	.shutdown = aw_shutdown,
	.id_table = aw_i2c_id,
};

static int __init aw_driver_init(void)
{
	return i2c_register_driver(THIS_MODULE, &aw_i2c_driver);
}

static void __exit aw_driver_exit(void)
{
	i2c_del_driver(&aw_i2c_driver);
}

module_init(aw_driver_init);
module_exit(aw_driver_exit);

MODULE_LICENSE("GPL v2");
MODULE_DESCRIPTION("AW86320 haptic driver (Coding-BR reconstruction)");
