// SPDX-License-Identifier: GPL-2.0
/*
 * ST21NFC reconstruction for NX809J. Derived in part from ST Microelectronics'
 * Google NFC driver, Copyright (C) 2016 ST Microelectronics S.A.,
 * Copyright (C) 2010 Stollmann E+V GmbH and Trusted Logic S.A.
 * NX809J-specific behavior is inferred from the original ARM64 module.
 */
#include <linux/clk.h>
#include <linux/delay.h>
#include <linux/gpio/consumer.h>
#include <linux/i2c.h>
#include <linux/interrupt.h>
#include <linux/miscdevice.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/of.h>
#include <linux/pm_wakeup.h>
#include <linux/poll.h>
#include <linux/slab.h>
#include <linux/uaccess.h>
#include <linux/workqueue.h>
#include <linux/kstrtox.h>

#define MAX_BUFFER_SIZE 260
#define ST21NFC_IDLE_CHARACTER 0x7e
#define DRIVER_VERSION "2.2.0.19"
#define ST21NFC_GET_WAKEUP _IOR(0xea, 1, unsigned int)
#define ST21NFC_PULSE_RESET _IOR(0xea, 2, unsigned int)
#define ST21NFC_SET_POLARITY_RISING _IOR(0xea, 3, unsigned int)
#define ST21NFC_SET_POLARITY_HIGH _IOR(0xea, 5, unsigned int)
#define ST21NFC_GET_POLARITY _IOR(0xea, 7, unsigned int)
#define ST21NFC_RECOVERY _IOR(0xea, 8, unsigned int)
#define ST21NFC_SPI_POWER _IOW(0xea, 9, unsigned int)

enum st21nfc_power_state { ST21NFC_IDLE, ST21NFC_ACTIVE, ST21NFC_ACTIVE_RW };
struct nfc_sub_power_stats { u64 count, duration, last_entry, last_exit; };
struct nfc_sub_power_stats_error {
	u64 header_payload, active_not_idle, idle_to_idle, active_rw_to_idle;
	u64 active_to_active, idle_to_active_ntf, act_rw_to_act_rw, idle_to_active_rw_ntf;
};

struct st21nfc_device {
	wait_queue_head_t read_wq;
	struct mutex read_mutex;
	struct mutex pidle_mutex;
	struct mutex irq_dir_mutex;
	struct i2c_client *client;
	struct miscdevice misc;
	u8 buffer[MAX_BUFFER_SIZE];
	bool irq_enabled, irq_wake_up;
	u8 reserved206[2];
	struct wakeup_source *ws;
	bool irq_is_attached, device_open;
	u8 reserved212[2];
	spinlock_t irq_lock;
	enum st21nfc_power_state pw_current;
	u32 read_state;
	int irq_pw_stats_idle, suspend_pidle;
	struct nfc_sub_power_stats pw_states[3];
	struct nfc_sub_power_stats_error pw_errors;
	struct workqueue_struct *power_wq;
	struct work_struct power_work;
	enum st21nfc_power_state snapshot_state;
	struct nfc_sub_power_stats snapshot_states[3];
	struct nfc_sub_power_stats_error snapshot_errors;
	bool clk_run;
	u8 reserved399[7];
	struct clk *clock;
	bool pinctrl_enabled;
	u8 reserved3a9[7];
	struct gpio_desc *gpiod_irq, *gpiod_reset, *gpiod_clkreq, *gpiod_pidle;
	bool pidle_active_low;
	u8 reserved3d1[3];
	unsigned int polarity_mode;
};

static_assert(offsetof(struct st21nfc_device, client) == 0xa8);
static_assert(offsetof(struct st21nfc_device, misc) == 0xb0);
static_assert(offsetof(struct st21nfc_device, buffer) == 0x100);
static_assert(offsetof(struct st21nfc_device, irq_enabled) == 0x204);
static_assert(offsetof(struct st21nfc_device, irq_is_attached) == 0x210);
static_assert(offsetof(struct st21nfc_device, irq_lock) == 0x214);
static_assert(offsetof(struct st21nfc_device, pw_states) == 0x228);
static_assert(offsetof(struct st21nfc_device, power_work) == 0x2d0);
static_assert(offsetof(struct st21nfc_device, snapshot_state) == 0x2f0);
static_assert(offsetof(struct st21nfc_device, clk_run) == 0x398);
static_assert(offsetof(struct st21nfc_device, gpiod_irq) == 0x3b0);
static_assert(offsetof(struct st21nfc_device, polarity_mode) == 0x3d4);
static_assert(sizeof(struct st21nfc_device) == 0x3d8);

struct zlog_mod_info;
extern struct zlog_client *zlog_register_client(struct zlog_mod_info *);
extern int zlog_client_record(struct zlog_client *, const char *, ...);
extern void zlog_client_notify(struct zlog_client *, int);
struct zlog_mod_info {
	u32 module_no, reserved;
	const char *client_name, *device_name, *ic_name, *module_name;
	void *ops;
};
static struct zlog_mod_info zlog_st21nfc_dev = {
	.module_no = 17, .client_name = "st21nfc_nfc", .device_name = "NFC",
	.ic_name = "st54j", .module_name = "ST",
};
struct zlog_client *zlog_st21nfc_client;

/* The callback and its opaque data are supplied by the SPI integration. */
static void (*st21nfc_st54spi_cb)(int event, void *data);
static void *st21nfc_st54spi_data;
void st21nfc_register_st54spi_cb(void (*cb)(int, void *), void *data);
void st21nfc_unregister_st54spi_cb(void);
void st21nfc_register_st54spi_cb(void (*cb)(int, void *), void *data)
{
	st21nfc_st54spi_data = data;
	st21nfc_st54spi_cb = cb;
}
void st21nfc_unregister_st54spi_cb(void)
{
	st21nfc_st54spi_cb = NULL;
	st21nfc_st54spi_data = NULL;
}

static noinline int st21nfc_ping(struct st21nfc_device *dev)
{
	int attempts, ret = -ENODEV;

	if (dev->device_open)
		return -EBUSY;

	i2c_master_recv(dev->client, dev->buffer, 1);
	gpiod_set_value(dev->gpiod_reset, 0);
	msleep(20);
	gpiod_set_value(dev->gpiod_reset, 1);
	usleep_range(10000, 11000);
	gpiod_set_value(dev->gpiod_reset, 0);
	msleep(20);
	gpiod_set_value(dev->gpiod_reset, 1);
	msleep(10);

	for (attempts = 0; attempts < 4; attempts++) {
		int received;
		u8 length;

		if (!gpiod_get_value(dev->gpiod_irq))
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


static bool st21nfc_gpio_valid(struct gpio_desc *gpio)
{
	return !IS_ERR_OR_NULL(gpio);
}

static void st21nfc_disable_irq(struct st21nfc_device *dev)
{
	unsigned long flags;

	spin_lock_irqsave(&dev->irq_lock, flags);
	if (dev->irq_enabled) {
		disable_irq_nosync(dev->client->irq);
		dev->irq_enabled = false;
	}
	spin_unlock_irqrestore(&dev->irq_lock, flags);
}

static irqreturn_t st21nfc_dev_irq_handler(int irq, void *data)
{
	struct st21nfc_device *dev = data;

	if (dev->ws)
		__pm_wakeup_event(dev->ws, 500);
	st21nfc_disable_irq(dev);
	wake_up(&dev->read_wq);
	return IRQ_HANDLED;
}

static void st21nfc_loc_set_polaritymode(struct st21nfc_device *dev,
					 unsigned int mode)
{
	struct i2c_client *client = dev->client;
	int ret;

	dev->polarity_mode = mode;
	if (dev->irq_is_attached) {
		devm_free_irq(&client->dev, client->irq, dev);
		dev->irq_is_attached = false;
	}
	ret = irq_set_irq_type(client->irq, mode == IRQF_TRIGGER_HIGH ?
			       IRQ_TYPE_LEVEL_HIGH : IRQ_TYPE_EDGE_RISING);
	if (ret)
		return;
	dev->irq_enabled = true;
	ret = devm_request_threaded_irq(&client->dev, client->irq,
			st21nfc_dev_irq_handler, NULL, mode, client->name, dev);
	if (ret)
		return;
	dev->irq_is_attached = true;
	st21nfc_disable_irq(dev);
}

/* Reset sequence shared by probe retry and the recovery ioctl. */
static int st21nfc_recovery(struct st21nfc_device *dev, bool reattach)
{
	struct i2c_client *client = dev->client;
	int ret = 0;

	mutex_lock(&dev->irq_dir_mutex);
	if (st21nfc_gpio_valid(dev->gpiod_reset)) {
		if (dev->irq_is_attached) {
			devm_free_irq(&client->dev, client->irq, dev);
			dev->irq_is_attached = false;
		}
		gpiod_set_value(dev->gpiod_reset, 0);
		usleep_range(10000, 11000);
		ret = gpiod_direction_output(dev->gpiod_irq, 1);
		if (ret) {
			ret = -ENODEV;
			goto out;
		}
		gpiod_set_value(dev->gpiod_irq, 1);
		usleep_range(10000, 11000);
		gpiod_set_value(dev->gpiod_reset, 1);
	}
	msleep(20);
	gpiod_set_value(dev->gpiod_irq, 0);
	msleep(20);
	gpiod_set_value(dev->gpiod_irq, 1);
	msleep(20);
	gpiod_set_value(dev->gpiod_irq, 0);
	msleep(20);
	gpiod_direction_input(dev->gpiod_irq);
	if (reattach) {
		dev->irq_enabled = true;
		ret = devm_request_threaded_irq(&client->dev, client->irq,
			st21nfc_dev_irq_handler, NULL, dev->polarity_mode,
			client->name, dev);
		if (ret) {
			ret = -ENODEV;
			goto out;
		}
		dev->irq_is_attached = true;
		st21nfc_disable_irq(dev);
	}
out:
	mutex_unlock(&dev->irq_dir_mutex);
	return ret;
}

static struct st21nfc_device *st21nfc_file_device(struct file *file)
{
	return container_of(file->private_data, struct st21nfc_device, misc);
}

static int st21nfc_dev_open(struct inode *inode, struct file *file)
{
	struct st21nfc_device *dev = st21nfc_file_device(file);
	if (dev->device_open)
		return -EBUSY;
	dev->device_open = true;
	return 0;
}

static int st21nfc_release(struct inode *inode, struct file *file)
{
	struct st21nfc_device *dev = st21nfc_file_device(file);

	if (dev->irq_is_attached) {
		st21nfc_disable_irq(dev);
		devm_free_irq(&dev->client->dev, dev->client->irq, dev);
		dev->irq_is_attached = false;
	}
	dev->device_open = false;
	return 0;
}

static __poll_t st21nfc_poll(struct file *file, poll_table *wait)
{
	struct st21nfc_device *dev = st21nfc_file_device(file);
	unsigned long flags;
	int level;
	__poll_t mask = 0;

	poll_wait(file, &dev->read_wq, wait);
	level = gpiod_get_value(dev->gpiod_irq);
	mutex_lock(&dev->irq_dir_mutex);
	spin_lock_irqsave(&dev->irq_lock, flags);
	if (level) {
		if (dev->irq_enabled) {
			disable_irq_nosync(dev->client->irq);
			dev->irq_enabled = false;
		}
		mask = EPOLLIN | EPOLLRDNORM;
	} else if (!dev->irq_enabled) {
		dev->irq_enabled = true;
		enable_irq(dev->client->irq);
	}
	spin_unlock_irqrestore(&dev->irq_lock, flags);
	mutex_unlock(&dev->irq_dir_mutex);
	return mask;
}

static ssize_t st21nfc_dev_read(struct file *file, char __user *buf,
			       size_t count, loff_t *offset)
{
	struct st21nfc_device *dev = st21nfc_file_device(file);
	ssize_t ret;

	if (!count)
		return 0;
	count = min_t(size_t, count, MAX_BUFFER_SIZE);
	if (!gpiod_get_value(dev->gpiod_irq)) {
		memset(dev->buffer, ST21NFC_IDLE_CHARACTER, count);
		return copy_to_user(buf, dev->buffer, count) ? -EFAULT : count;
	}
	mutex_lock(&dev->read_mutex);
	ret = i2c_master_recv(dev->client, dev->buffer, count);
	if (ret < 0 && zlog_st21nfc_client) {
		zlog_client_record(zlog_st21nfc_client,
				 "stn21fc i2c master receive error ret=%d", (int)ret);
		zlog_client_notify(zlog_st21nfc_client, 2);
	}
	mutex_unlock(&dev->read_mutex);
	if (ret < 0)
		return ret;
	if (ret > count)
		return -EIO;
	return copy_to_user(buf, dev->buffer, ret) ? -EFAULT : ret;
}

static ssize_t st21nfc_dev_write(struct file *file, const char __user *buf,
				size_t count, loff_t *offset)
{
	struct st21nfc_device *dev = st21nfc_file_device(file);
	u8 *data;
	int ret;

	count = min_t(size_t, count, MAX_BUFFER_SIZE);
	data = memdup_user(buf, count);
	if (IS_ERR_OR_NULL(data))
		return -EFAULT;
	ret = i2c_master_send(dev->client, data, count);
	if (ret < 0 && ret != -ENOTCONN && zlog_st21nfc_client) {
		zlog_client_record(zlog_st21nfc_client,
				 "st21nfc i2c master send error ret=%d", ret);
		zlog_client_notify(zlog_st21nfc_client, 1);
	}
	kfree(data);
	return ret == count ? ret : -EIO;
}

static long st21nfc_dev_ioctl(struct file *file, unsigned int cmd,
			      unsigned long arg)
{
	struct st21nfc_device *dev = st21nfc_file_device(file);
	unsigned int value;

	if (_IOC_TYPE(cmd) != 0xea)
		return -ENOTTY;
	switch (cmd) {
	case ST21NFC_GET_WAKEUP:
		return !!gpiod_get_value(dev->gpiod_irq);
	case ST21NFC_PULSE_RESET:
	case 0xea02:
		if (st21nfc_gpio_valid(dev->gpiod_reset)) {
			if (st21nfc_st54spi_cb)
				st21nfc_st54spi_cb(1, st21nfc_st54spi_data);
			gpiod_set_value(dev->gpiod_reset, 0);
			msleep(20);
			gpiod_set_value(dev->gpiod_reset, 1);
			usleep_range(10000, 11000);
			gpiod_set_value(dev->gpiod_reset, 0);
			msleep(20);
			gpiod_set_value(dev->gpiod_reset, 1);
			if (st21nfc_st54spi_cb)
				st21nfc_st54spi_cb(0, st21nfc_st54spi_data);
		}
		dev->read_state = 0;
		return 0;
	case ST21NFC_SET_POLARITY_RISING:
	case 0xea03:
		st21nfc_loc_set_polaritymode(dev, IRQF_TRIGGER_RISING);
		return 0;
	case ST21NFC_SET_POLARITY_HIGH:
	case 0xea05:
		st21nfc_loc_set_polaritymode(dev, IRQF_TRIGGER_HIGH);
		return 0;
	case ST21NFC_GET_POLARITY:
	case 0xea07:
		return dev->polarity_mode;
	case ST21NFC_RECOVERY:
	case 0xea08:
		return st21nfc_recovery(dev, true);
	case ST21NFC_SPI_POWER:
		if (copy_from_user(&value, (void __user *)arg, sizeof(value)))
			return -EFAULT;
		if (st21nfc_st54spi_cb)
			st21nfc_st54spi_cb(value ? 3 : 2, st21nfc_st54spi_data);
		return 0;
	default:
		return -EINVAL;
	}
}

static const struct file_operations st21nfc_dev_fops = {
	.owner = THIS_MODULE,
	.open = st21nfc_dev_open,
	.release = st21nfc_release,
	.read = st21nfc_dev_read,
	.write = st21nfc_dev_write,
	.poll = st21nfc_poll,
	.unlocked_ioctl = st21nfc_dev_ioctl,
	.llseek = noop_llseek,
};

static void st21nfc_pstate_wq(struct work_struct *work)
{
	struct st21nfc_device *dev = container_of(work, struct st21nfc_device,
						  power_work);
	u64 now = ktime_to_ms(ktime_get_boottime());
	int level = gpiod_get_value(dev->gpiod_pidle);
	enum st21nfc_power_state next = (dev->pidle_active_low ? !level : !!level)
		? ST21NFC_ACTIVE : ST21NFC_IDLE;
	enum st21nfc_power_state old;

	mutex_lock(&dev->pidle_mutex);
	old = dev->pw_current;
	if (old == next) {
		if (next != ST21NFC_IDLE || dev->pw_states[old].last_entry) {
			if (next == ST21NFC_IDLE)
				dev->pw_errors.idle_to_idle++;
			else if (next == ST21NFC_ACTIVE)
				dev->pw_errors.active_to_active++;
			else
				dev->pw_errors.act_rw_to_act_rw++;
			goto out;
		}
	} else if (old != ST21NFC_IDLE && next != ST21NFC_IDLE) {
		dev->pw_errors.active_not_idle++;
	} else if (old == ST21NFC_ACTIVE_RW && next == ST21NFC_IDLE) {
		dev->pw_errors.active_rw_to_idle++;
	}
	dev->pw_current = next;
	dev->pw_states[old].last_exit = now;
	dev->pw_states[old].duration += now - dev->pw_states[old].last_entry;
	dev->pw_states[next].last_entry = now;
	dev->pw_states[next].count++;
out:
	mutex_unlock(&dev->pidle_mutex);
}

static irqreturn_t st21nfc_dev_power_stats_handler(int irq, void *data)
{
	struct st21nfc_device *dev = data;

	queue_work(dev->power_wq, &dev->power_work);
	return IRQ_HANDLED;
}

static u64 st21nfc_power_duration(struct st21nfc_device *dev,
				 enum st21nfc_power_state state, u64 now)
{
	return dev->snapshot_states[state].duration +
		(dev->snapshot_state == state ? now - dev->snapshot_states[state].last_entry : 0);
}

static ssize_t i2c_addr_show(struct device *device, struct device_attribute *attr,
			     char *buf)
{
	struct st21nfc_device *dev = dev_get_drvdata(device);

	return scnprintf(buf, PAGE_SIZE, "0x%.2x\n", dev->client->addr);
}

static ssize_t i2c_addr_store(struct device *device, struct device_attribute *attr,
			      const char *buf, size_t count)
{
	struct st21nfc_device *dev = dev_get_drvdata(device);
	long long addr;
	int ret;

	if (!dev || !dev->client)
		return 0;
	ret = kstrtoll(buf, 10, &addr);
	if (ret)
		return -EINVAL;
	mutex_lock(&dev->read_mutex);
	dev->client->addr = (u16)addr;
	mutex_unlock(&dev->read_mutex);
	return count;
}

static ssize_t version_show(struct device *device, struct device_attribute *attr,
			    char *buf)
{
	return scnprintf(buf, PAGE_SIZE, "%s\n", DRIVER_VERSION);
}

static ssize_t power_stats_show(struct device *dev,
					struct device_attribute *attr,
					char *buf)
{
	struct st21nfc_device *data = dev_get_drvdata(dev);
	u64 current_time_ms;
	u64 idle_duration;
	u64 active_ce_duration;
	u64 active_rw_duration;

	mutex_lock(&data->pidle_mutex);

	data->snapshot_state = data->pw_current;
	data->snapshot_errors = data->pw_errors;
	memcpy(data->snapshot_states, data->pw_states,
	       3 * sizeof(struct nfc_sub_power_stats));

	mutex_unlock(&data->pidle_mutex);

	current_time_ms = ktime_to_ms(ktime_get_boottime());
	idle_duration = st21nfc_power_duration(data, ST21NFC_IDLE,
					       current_time_ms);
	active_ce_duration = st21nfc_power_duration(data, ST21NFC_ACTIVE,
						    current_time_ms);
	active_rw_duration = st21nfc_power_duration(data, ST21NFC_ACTIVE_RW,
						    current_time_ms);

	return scnprintf(buf, PAGE_SIZE,
		"NFC subsystem\n"
		"Idle mode:\n"
		"\tCumulative count: 0x%llx\n"
		"\tCumulative duration msec: 0x%llx\n"
		"\tLast entry timestamp msec: 0x%llx\n"
		"\tLast exit timestamp msec: 0x%llx\n"
		"Active mode:\n"
		"\tCumulative count: 0x%llx\n"
		"\tCumulative duration msec: 0x%llx\n"
		"\tLast entry timestamp msec: 0x%llx\n"
		"\tLast exit timestamp msec: 0x%llx\n"
		"Active Reader/Writer mode:\n"
		"\tCumulative count: 0x%llx\n"
		"\tCumulative duration msec: 0x%llx\n"
		"\tLast entry timestamp msec: 0x%llx\n"
		"\tLast exit timestamp msec: 0x%llx\n"
		"\nError transition header --> payload state machine: 0x%llx\n"
		"Error transition from an Active state when not in Idle state: 0x%llx\n"
		"Error transition from Idle state to Idle state: 0x%llx\n"
		"Warning transition from Active Reader/Writer state to Idle state: 0x%llx\n"
		"Error transition from Active state to Active state: 0x%llx\n"
		"Error transition from Idle state to Active state with notification: 0x%llx\n"
		"Error transition from Active Reader/Writer state to Active Reader/Writer state: 0x%llx\n"
		"Error transition from Idle state to Active Reader/Writer state with notification: 0x%llx\n"
		"\nTotal uptime: 0x%llx Cumulative modes time: 0x%llx\n",
		data->snapshot_states[ST21NFC_IDLE].count,
		idle_duration,
		data->snapshot_states[ST21NFC_IDLE].last_entry,
		data->snapshot_states[ST21NFC_IDLE].last_exit,
		data->snapshot_states[ST21NFC_ACTIVE].count,
		active_ce_duration,
		data->snapshot_states[ST21NFC_ACTIVE].last_entry,
		data->snapshot_states[ST21NFC_ACTIVE].last_exit,
		data->snapshot_states[ST21NFC_ACTIVE_RW].count,
		active_rw_duration,
		data->snapshot_states[ST21NFC_ACTIVE_RW].last_entry,
		data->snapshot_states[ST21NFC_ACTIVE_RW].last_exit,
		data->snapshot_errors.header_payload,
		data->snapshot_errors.active_not_idle,
		data->snapshot_errors.idle_to_idle,
		data->snapshot_errors.active_rw_to_idle,
		data->snapshot_errors.active_to_active,
		data->snapshot_errors.idle_to_active_ntf,
		data->snapshot_errors.act_rw_to_act_rw,
		data->snapshot_errors.idle_to_active_rw_ntf,
		current_time_ms,
		idle_duration + active_ce_duration + active_rw_duration);
}

static DEVICE_ATTR_RW(i2c_addr);
static DEVICE_ATTR_RO(version);
static DEVICE_ATTR_RO(power_stats);

static struct attribute *st21nfc_attrs[] = {
	&dev_attr_i2c_addr.attr, &dev_attr_version.attr,
	&dev_attr_power_stats.attr, NULL,
};
static const struct attribute_group st21nfc_attr_grp = { .attrs = st21nfc_attrs };

static int st21nfc_probe(struct i2c_client *client)
{
	struct device *device = &client->dev;
	struct st21nfc_device *dev;
	u32 retry, clk_gpio_flags;
	int ret, attempts, pidle_irq;
	bool pidle_irq_requested = false;

	if (!i2c_check_functionality(client->adapter, I2C_FUNC_I2C))
		return -ENODEV;
	dev = devm_kzalloc(device, sizeof(*dev), GFP_KERNEL);
	if (!dev)
		return -ENOMEM;
	dev->client = client;
	mutex_init(&dev->read_mutex);
	mutex_init(&dev->pidle_mutex);
	mutex_init(&dev->irq_dir_mutex);
	spin_lock_init(&dev->irq_lock);
	init_waitqueue_head(&dev->read_wq);

	dev->gpiod_irq = devm_gpiod_get(device, "irq", GPIOD_IN);
	if (IS_ERR_OR_NULL(dev->gpiod_irq))
		return -ENODEV;
	dev->gpiod_reset = devm_gpiod_get(device, "reset", GPIOD_OUT_HIGH);
	if (IS_ERR_OR_NULL(dev->gpiod_reset))
		return -ENODEV;
	dev->gpiod_pidle = devm_gpiod_get(device, "pidle", GPIOD_IN);
	if (st21nfc_gpio_valid(dev->gpiod_pidle)) {
		dev->pidle_active_low = device_property_present(device, "st,pidle_active_low");
		dev->power_wq = create_workqueue("st_pstate_work");
		if (!dev->power_wq)
			return -ENODEV;
		INIT_WORK(&dev->power_work, st21nfc_pstate_wq);
		pidle_irq = gpiod_to_irq(dev->gpiod_pidle);
		dev->irq_pw_stats_idle = pidle_irq;
		ret = irq_set_irq_type(pidle_irq, IRQ_TYPE_EDGE_BOTH);
		if (ret)
			goto err_workqueue;
		ret = devm_request_threaded_irq(device, pidle_irq, st21nfc_dev_power_stats_handler,
			NULL, IRQF_TRIGGER_RISING | IRQF_TRIGGER_FALLING,
			"st21nfc_pw_stats_idle_handle", dev);
		if (ret)
			goto err_workqueue;
		pidle_irq_requested = true;
	}
	dev->gpiod_clkreq = devm_gpiod_get(device, "clkreq", GPIOD_IN);
	if (st21nfc_gpio_valid(dev->gpiod_clkreq)) {
		ret = of_property_read_u32_index(device->of_node, "clkreq-gpios", 1, &clk_gpio_flags);
		if (ret)
			goto err_workqueue;
		dev->pinctrl_enabled = device_property_present(device, "st,clk_pinctrl");
		dev->clk_run = dev->pinctrl_enabled;
	}
	client->irq = gpiod_to_irq(dev->gpiod_irq);
	if (of_property_read_u32_array(device->of_node, "i2c-retry", &retry, 1))
		retry = 0;
	client->adapter->retries = retry;
	for (attempts = 0; attempts < 3; attempts++) {
		ret = st21nfc_ping(dev);
		if (!ret)
			break;
		st21nfc_recovery(dev, false);
	}
	if (attempts == 3) {
		ret = st21nfc_ping(dev);
		if (ret)
			goto err_workqueue;
	}
	dev->misc.minor = MISC_DYNAMIC_MINOR;
	dev->misc.name = "st21nfc";
	dev->misc.fops = &st21nfc_dev_fops;
	dev->misc.parent = device;
	i2c_set_clientdata(client, dev);
	ret = misc_register(&dev->misc);
	if (ret)
		goto err_workqueue;
	zlog_st21nfc_client = zlog_register_client(&zlog_st21nfc_dev);
	ret = sysfs_create_group(&device->kobj, &st21nfc_attr_grp);
	if (ret)
		goto err_misc;
	dev->ws = wakeup_source_register(NULL, "st21nfc");
	return 0;

err_misc:
	misc_deregister(&dev->misc);
err_workqueue:
	if (pidle_irq_requested)
		devm_free_irq(device, dev->irq_pw_stats_idle, dev);
	if (dev->power_wq)
		destroy_workqueue(dev->power_wq);
	return ret;
}

static void st21nfc_remove(struct i2c_client *client)
{
	struct st21nfc_device *dev = i2c_get_clientdata(client);

	if (!IS_ERR_OR_NULL(dev->clock) && dev->clk_run) {
		clk_disable(dev->clock);
		clk_unprepare(dev->clock);
		dev->clk_run = false;
	}
	misc_deregister(&dev->misc);
	sysfs_remove_group(&client->dev.kobj, &st21nfc_attr_grp);
	if (dev->ws) {
		wakeup_source_unregister(dev->ws);
		dev->ws = NULL;
	}
	if (dev->power_wq) {
		devm_free_irq(&client->dev, dev->irq_pw_stats_idle, dev);
		destroy_workqueue(dev->power_wq);
	}
}

static int st21nfc_suspend(struct device *device)
{
	struct st21nfc_device *dev = dev_get_drvdata(device);

	if (dev->irq_enabled && !irq_set_irq_wake(dev->client->irq, 1))
		dev->irq_wake_up = true;
	if (st21nfc_gpio_valid(dev->gpiod_pidle))
		dev->suspend_pidle = gpiod_get_value(dev->gpiod_pidle);
	return 0;
}

static int st21nfc_resume(struct device *device)
{
	struct st21nfc_device *dev = dev_get_drvdata(device);
	int level;

	if (dev->irq_wake_up && !irq_set_irq_wake(dev->client->irq, 0))
		dev->irq_wake_up = false;
	if (st21nfc_gpio_valid(dev->gpiod_pidle)) {
		level = gpiod_get_value(dev->gpiod_pidle);
		if (dev->suspend_pidle != level || (!level && dev->pw_current == ST21NFC_ACTIVE) ||
		    (level && dev->pw_current == ST21NFC_IDLE))
			queue_work(dev->power_wq, &dev->power_work);
	}
	return 0;
}

static const struct dev_pm_ops st21nfc_pm_ops = {
	SET_SYSTEM_SLEEP_PM_OPS(st21nfc_suspend, st21nfc_resume)
};
static const struct of_device_id st21nfc_of_match[] = {
	{ .compatible = "st,st21nfc" }, { }
};
MODULE_DEVICE_TABLE(of, st21nfc_of_match);
static const struct i2c_device_id st21nfc_id[] = {
	{ "st21nfc", 0 }, { }
};
static struct i2c_driver st21nfc_driver = {
	.driver = {
		.name = "st21nfc",
		.of_match_table = st21nfc_of_match,
		.pm = &st21nfc_pm_ops,
	},
	.probe = st21nfc_probe,
	.remove = st21nfc_remove,
	.id_table = st21nfc_id,
};
module_i2c_driver(st21nfc_driver);
MODULE_AUTHOR("STMicroelectronics");
MODULE_DESCRIPTION("NFC ST21NFC driver");
MODULE_VERSION(DRIVER_VERSION);
MODULE_LICENSE("GPL");
