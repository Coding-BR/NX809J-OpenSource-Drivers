// SPDX-License-Identifier: GPL-2.0-only
/*
 * Offline reconstruction of the NX809J AWP1921 driver.
 * Private layout and behavior are inferred from the stock ARM64 ELF.
 * This candidate has not been validated on hardware.
 */
#include <linux/module.h>
#include <linux/i2c.h>
#include <linux/gpio.h>
#include <linux/gpio/consumer.h>
#include <linux/of_gpio.h>
#include <linux/interrupt.h>
#include <linux/delay.h>
#include <linux/proc_fs.h>
#include <linux/uaccess.h>
#include <linux/workqueue.h>
#include <linux/slab.h>
#include <linux/swab.h>

/* The line numbers identify the corresponding sites in the stock module. */
#define AWP_DBG(fn, line, fmt, ...) \
	printk(KERN_ERR "AWP1921/D:[%s,%d]:" fmt, fn, line, ##__VA_ARGS__)
#define AWP_ERR(fn, line, fmt, ...) \
	printk(KERN_ERR "AWP1921/E:[%s,%d]:" fmt, fn, line, ##__VA_ARGS__)
#define AWP_INFO(fn, line, fmt, ...) \
	printk(KERN_INFO "AWP1921/I:[%s,%d]:" fmt, fn, line, ##__VA_ARGS__)

struct awp1921_data {
	struct i2c_client *client;
	struct device *dev;
	u16 chip_id;
	u16 reserved;
	int power_gpio;
	int irq_gpio;
	u8 private_pad[0x824 - 0x1c];
	int enabled;
	u32 speed;
	u16 freq;
	u16 reserved2;
	struct delayed_work check_work;
};
static_assert(offsetof(struct awp1921_data, power_gpio) == 0x14);
static_assert(offsetof(struct awp1921_data, irq_gpio) == 0x18);
static_assert(offsetof(struct awp1921_data, enabled) == 0x824);
static_assert(offsetof(struct awp1921_data, speed) == 0x828);
static_assert(offsetof(struct awp1921_data, freq) == 0x82c);
static_assert(offsetof(struct awp1921_data, check_work) == 0x830);
static_assert(sizeof(struct awp1921_data) == 0x898);

struct awp1921_data *mAWP1921;
struct proc_dir_entry *micro_pump_proc_entry;
static char g_chip_id[32] = "-1";

static noinline int awp1921_i2c_read(struct awp1921_data *data, u8 reg, u16 *result)
{
	u16 raw = 0;
	struct i2c_msg msgs[2] = {
		{ .addr = data->client->addr, .len = 1, .buf = &reg },
		{ .addr = data->client->addr, .flags = I2C_M_RD,
		  .len = 2, .buf = (u8 *)&raw },
	};
	int count = 5, ret;

	do {
		ret = i2c_transfer(data->client->adapter, msgs, 2);
		if (ret >= 0) {
			*result = swab16(raw);
			return 0;
		}
		AWP_ERR(__func__, 164, "i2c read error reg: 0x%02x, ret= %d cnt= %d", reg, ret, count);
		usleep_range(2000, 3000);
	} while (--count != -1);
	AWP_ERR(__func__, 171, "i2c read error!");
	return -1;
}

static noinline void awp1921_i2c_write(struct awp1921_data *data, u16 reg, u32 value)
{
	u8 bytes[3] = { reg, value >> 8, value };
	struct i2c_msg msg = { .addr = data->client->addr, .len = 3, .buf = bytes };
	char dump[1024], part[10];
	int count = 5, ret;
	int i;

	do {
		memset(dump, 0, sizeof(dump));
		for (i = 0; i < ARRAY_SIZE(bytes); i++) {
			size_t used, length;

			sprintf(part, "%02X ", bytes[i]);
			used = strnlen(dump, sizeof(dump));
			length = strnlen(part, sizeof(part));
			if (used < sizeof(dump) && length < sizeof(dump) - used) {
				memcpy(dump + used, part, length);
				dump[used + length] = '\0';
			}
		}
		AWP_DBG("dump_data", 56, "%s\n", dump);
		ret = i2c_transfer(data->client->adapter, &msg, 1);
		if (ret == 1)
			return;
		/* The stock diagnostic reports -1 for every unsuccessful transfer. */
		AWP_ERR(__func__, 94, "awp1921 i2c write error reg: 0x%04x data: 0x%04x, ret= %d cnt= %d",
			reg, value & 0xffff, -1, count);
		usleep_range(2000, 3000);
	} while (--count != -1);
	AWP_ERR(__func__, 102, "i2c write error!");
}

static noinline void soft_reset(struct awp1921_data *data)
{
	awp1921_i2c_write(data, 1, 0x5283);
	msleep(10);
}

/* The periodic callback must never synchronously wait for itself. */
static noinline void awp1921_apply_pump(struct awp1921_data *data, int on,
                                        bool cancel_check)
{
	AWP_DBG("enableMicroPump", 243, "enter,on=%d\n", on);
	if (data->power_gpio < 0)
		return;
	if (!on) {
		if (cancel_check)
			cancel_delayed_work_sync(&data->check_work);
		awp1921_i2c_write(data, 6, 8);
		data->enabled = 0;
		gpiod_direction_output_raw(gpio_to_desc(data->power_gpio), 0);
		AWP_INFO("enableMicroPump", 268, "on=%d", on);
		return;
	}
	gpiod_direction_output_raw(gpio_to_desc(data->power_gpio), 1);
	if (!data->enabled) {
		soft_reset(data);
		usleep_range(450000, 500000);
	}
	awp1921_i2c_write(data, 0x13, 0x401f);
	awp1921_i2c_write(data, 0x14, ((data->speed & 0x1f) << 2) | 2);
	awp1921_i2c_write(data, 0x15, data->freq);
	awp1921_i2c_write(data, 6, 4);
	data->enabled = 1;
	if (cancel_check)
		cancel_delayed_work_sync(&data->check_work);
	queue_delayed_work_on(WORK_CPU_UNBOUND, system_wq, &data->check_work, 15000);
	AWP_INFO("enableMicroPump", 268, "on=%d", on);
}

/* Normal callers still drain outstanding work before changing the pump. */
static noinline __attribute__((used)) void enableMicroPump(struct awp1921_data *data, int on)
{
	awp1921_apply_pump(data, on, true);
}

static void awp1921_check_handle(struct work_struct *work)
{
	u16 value = 0;
	struct awp1921_data *data = mAWP1921;

	awp1921_i2c_read(data, 0x14, &value);
	AWP_DBG(__func__, 280, "check addr=0x14,value=0x%04X", value);
	awp1921_i2c_read(data, 0x15, &value);
	AWP_DBG(__func__, 283, "check addr=0x15,value=0x%04X", value);
	awp1921_i2c_read(data, 2, &value);
	AWP_DBG(__func__, 286, "check addr=0x02,value=0x%04X", value);
	if (!(value & 0x20))
		queue_delayed_work_on(WORK_CPU_UNBOUND, system_wq, &data->check_work, 15000);
	else {
		AWP_DBG(__func__, 289, "check addr=0x02 & 0x20,bit6 is 1,reset");
		/* This callback owns check_work and cannot wait for its completion. */
		awp1921_apply_pump(data, 0, false);
		awp1921_apply_pump(data, 1, false);
	}
}

static irqreturn_t awp1921_irq_handle(int irq, void *context)
{
	struct awp1921_data *data = context;
	u16 value = 0;
	int i;

	AWP_DBG("awp1921GetState", 222, "enter\n");
	if (!awp1921_i2c_read(data, 2, &value))
		AWP_DBG("awp1921GetState", 225, "status reg=0x%04X", value);
	AWP_ERR(__func__, 621, "awp1921 status reg: 0x%X", value);
	for (i = 0; i < 0x1f; i++) {
		value = 0;
		awp1921_i2c_read(data, i, &value);
		AWP_DBG("dumpAllRegister", 186, "addr=0x%02X,value=0x%04X", i, value);
	}
	return IRQ_HANDLED;
}

static ssize_t get_ic_id(struct file *file, char __user *buf, size_t count, loff_t *pos)
{
	if (*pos)
		return 0;
	return simple_read_from_buffer(buf, count, pos, g_chip_id, strnlen(g_chip_id, sizeof(g_chip_id)));
}

static ssize_t enable_show(struct file *file, char __user *buf, size_t count, loff_t *pos)
{
	char tmp[30];
	int len;

	if (*pos)
		return 0;
	len = snprintf(tmp, sizeof(tmp), "%u\n", mAWP1921->enabled);
	return simple_read_from_buffer(buf, count, pos, tmp, len);
}

static ssize_t freq_show(struct file *file, char __user *buf, size_t count, loff_t *pos)
{
	char tmp[30];
	int len;

	if (*pos)
		return 0;
	len = snprintf(tmp, sizeof(tmp), "%u\n", mAWP1921->freq);
	return simple_read_from_buffer(buf, count, pos, tmp, len);
}

static ssize_t speed_show(struct file *file, char __user *buf, size_t count, loff_t *pos)
{
	char tmp[30];
	int len, speed;

	if (*pos)
		return 0;
	speed = (int)mAWP1921->speed * 10 / 3;
	len = snprintf(tmp, sizeof(tmp), "%u\n", speed);
	return simple_read_from_buffer(buf, count, pos, tmp, len);
}

/* The stock proc handlers return the truncated count. */
static int copy_value(char *dst, const char __user *src, size_t *count, size_t limit)
{
	if (*count > limit)
		*count = limit;
	memset(dst, 0, limit + 1);
	return copy_from_user(dst, src, *count) ? -EINVAL : 0;
}

static ssize_t enable_store(struct file *file, const char __user *buf, size_t count, loff_t *pos)
{
	char tmp[10];
	unsigned int value;

	if (copy_value(tmp, buf, &count, 9) || kstrtouint(tmp, 0, &value))
		return -EINVAL;
	enableMicroPump(mAWP1921, !!value);
	return count;
}

static ssize_t freq_store(struct file *file, const char __user *buf, size_t count, loff_t *pos)
{
	char tmp[10];
	unsigned int value;
	struct awp1921_data *data = mAWP1921;

	if (copy_value(tmp, buf, &count, 9) || kstrtouint(tmp, 0, &value))
		return -EINVAL;
	data->freq = min(value, 0xffffU);
	if (data->enabled > 0)
		awp1921_i2c_write(data, 0x15, data->freq);
	return count;
}

static ssize_t speed_store(struct file *file, const char __user *buf, size_t count, loff_t *pos)
{
	char tmp[10];
	unsigned int value, scaled;
	struct awp1921_data *data = mAWP1921;

	if (copy_value(tmp, buf, &count, 9))
		return -EINVAL;
	if (!strcmp(tmp, "high\n"))
		scaled = 0x18;
	else if (!strcmp(tmp, "mid\n"))
		scaled = 0x14;
	else if (!strcmp(tmp, "low\n"))
		scaled = 0x12;
	else {
		if (kstrtouint(tmp, 0, &value))
			return -EINVAL;
		value *= 3;
		scaled = value < 0x118 ? value / 10 : 0x1b;
	}
	data->speed = scaled;
	if (data->enabled > 0)
		awp1921_i2c_write(data, 0x14, ((scaled & 0x1f) << 2) | 2);
	return count;
}

static ssize_t reg_show(struct file *file, char __user *buf, size_t count, loff_t *pos)
{
	char tmp[0x514] = {};
	size_t len = 0;
	u16 value = 0;
	int i;

	if (*pos)
		return 0;
	for (i = 0; i < 0x1f; i++) {
		awp1921_i2c_read(mAWP1921, i, &value);
		len += snprintf(tmp + len, sizeof(tmp) - len,
				 "reg:0x%02x=0x%04x\n", i, value);
	}
	return simple_read_from_buffer(buf, count, pos, tmp, len);
}

static ssize_t reg_store(struct file *file, const char __user *buf, size_t count, loff_t *pos)
{
	char tmp[15];
	unsigned int reg, value;

	if (copy_value(tmp, buf, &count, 14))
		return -EINVAL;
	if (sscanf(tmp, "%x %x", &reg, &value) == 2)
		awp1921_i2c_write(mAWP1921, reg & 0xff, value & 0xffff);
	return count;
}

static const struct proc_ops proc_ops_icid = { .proc_read = get_ic_id };
static const struct proc_ops proc_ops_micropump = { .proc_read = enable_show, .proc_write = enable_store };
static const struct proc_ops proc_ops_speed = { .proc_read = speed_show, .proc_write = speed_store };
static const struct proc_ops proc_ops_freq = { .proc_read = freq_show, .proc_write = freq_store };
static const struct proc_ops proc_ops_reg = { .proc_read = reg_show, .proc_write = reg_store };

static void remove_pump_proc_entry(void)
{
	if (!micro_pump_proc_entry)
		return;
	remove_proc_entry("icid", micro_pump_proc_entry);
	remove_proc_entry("enable", micro_pump_proc_entry);
	remove_proc_entry("speed", micro_pump_proc_entry);
	remove_proc_entry("freq", micro_pump_proc_entry);
	remove_proc_entry("reg", micro_pump_proc_entry);
	remove_proc_entry("driver/micropump", NULL);
	micro_pump_proc_entry = NULL;
}

static void create_pump_proc_entry(void)
{
	micro_pump_proc_entry = proc_mkdir("driver/micropump", NULL);
	if (!micro_pump_proc_entry)
		return;
	proc_create("icid", 0664, micro_pump_proc_entry, &proc_ops_icid);
	proc_create("enable", 0664, micro_pump_proc_entry, &proc_ops_micropump);
	proc_create("speed", 0664, micro_pump_proc_entry, &proc_ops_speed);
	proc_create("freq", 0664, micro_pump_proc_entry, &proc_ops_freq);
	proc_create("reg", 0222, micro_pump_proc_entry, &proc_ops_reg);
}

static int awp1921_i2c_probe(struct i2c_client *client)
{
	struct awp1921_data *data;
	u16 chip = 0;
	int ret, irq;

	if (!i2c_check_functionality(client->adapter, I2C_FUNC_I2C))
		return -EIO;
	data = devm_kzalloc(&client->dev, sizeof(*data), GFP_KERNEL);
	mAWP1921 = data;
	if (!data)
		return -1;
	data->client = client;
	data->dev = &client->dev;
	i2c_set_clientdata(client, data);
	data->irq_gpio = of_get_named_gpio(client->dev.of_node, "irq-gpio", 0);
	if (data->irq_gpio < 0)
		return -EPROBE_DEFER;
	ret = gpio_request(data->irq_gpio, "awp1921_irq_gpio");
	if (ret < 0)
		return ret;
	data->power_gpio = of_get_named_gpio(client->dev.of_node, "power-en", 0);
	if (data->power_gpio < 0) {
		ret = -EPROBE_DEFER;
		goto free_irq_gpio;
	}
	ret = gpio_request(data->power_gpio, "awp1921_power_en");
	if (ret < 0)
		goto free_irq_gpio;
	gpiod_direction_output_raw(gpio_to_desc(data->power_gpio), 1);
	irq = gpiod_to_irq(gpio_to_desc(data->irq_gpio));
	ret = devm_request_threaded_irq(data->dev, irq, NULL, awp1921_irq_handle,
					IRQF_TRIGGER_FALLING | IRQF_ONESHOT, "awp1921", data);
	if (ret) {
		irq = gpiod_to_irq(gpio_to_desc(data->irq_gpio));
		pr_err("AWP1921: failed to request IRQ %d: %d\n", irq, ret);
		goto free_gpios;
	}
	create_pump_proc_entry();
	ret = awp1921_i2c_read(data, 0x1e, &chip);
	if (ret) {
		remove_pump_proc_entry();
		gpiod_direction_output_raw(gpio_to_desc(data->power_gpio), 0);
		goto free_gpios;
	}
	if (chip == 0x5081) {
		data->chip_id = chip;
		strscpy(g_chip_id, "awp1921", sizeof(g_chip_id));
	} else {
		data->chip_id = 0xffff;
	}
	data->speed = 0x18;
	data->freq = 4;
	INIT_DELAYED_WORK(&data->check_work, awp1921_check_handle);
	enableMicroPump(data, 0);
	return 0;
free_gpios:
	gpio_free(data->irq_gpio);
	gpio_free(data->power_gpio);
	return ret;
free_irq_gpio:
	gpio_free(data->irq_gpio);
	return ret;
}

static void awp1921_i2c_remove(struct i2c_client *client)
{
	struct awp1921_data *data = mAWP1921;

	cancel_delayed_work_sync(&data->check_work);
	remove_pump_proc_entry();
	/* The observed stock remove path omits GPIO release. Review before use. */
}

static void awp1921_i2c_shutdown(struct i2c_client *client)
{
	printk(KERN_INFO "%s enter", __func__);
}

static const struct of_device_id awp1921_dt_match[] = {
	{ .compatible = "zte,awp1921" }, {}
};
static const struct i2c_device_id awp1921_i2c_id[] = {
	{ "awp1921", 0 }, {}
};
MODULE_DEVICE_TABLE(i2c, awp1921_i2c_id);
static struct i2c_driver awp1921_i2c_driver = {
	.driver = { .name = "awp1921", .of_match_table = awp1921_dt_match },
	.probe = awp1921_i2c_probe,
	.remove = awp1921_i2c_remove,
	.shutdown = awp1921_i2c_shutdown,
	.id_table = awp1921_i2c_id,
};
static int __init awp1921_init(void)
{
	return i2c_add_driver(&awp1921_i2c_driver);
}
static void __exit awp1921_exit(void)
{
	i2c_del_driver(&awp1921_i2c_driver);
}
module_init(awp1921_init);
module_exit(awp1921_exit);
MODULE_LICENSE("GPL v2");
MODULE_DESCRIPTION("AWP1921 Driver");
