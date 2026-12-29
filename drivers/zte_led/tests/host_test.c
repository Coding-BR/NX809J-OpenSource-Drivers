#define ZTE_LED_HOST_TEST
#include "../zte_led.c"
#include <dirent.h>

#ifdef ZTE_LED_THREADED_TEST
#include <pthread.h>
static pthread_mutex_t race_lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t race_cond = PTHREAD_COND_INITIALIZER;
static struct work_struct *race_work;
static bool request_entered, cancel_entered, request_released, worker_done, removed;
static struct mutex *race_io_lock;
static bool watch_io_lock, flash_bus_entered, flash_bus_released, io_done, reset_done;
static int io_attempted;

void host_mutex_lock(struct mutex *lock)
{
	if (lock == race_io_lock) {
		pthread_mutex_lock(&race_lock);
		if (watch_io_lock) {
			io_attempted++;
			pthread_cond_broadcast(&race_cond);
		}
		pthread_mutex_unlock(&race_lock);
	}
	pthread_mutex_lock(&lock->native);
}
#endif

struct host_state {
	int failures;
	int send_failures;
	int bus_requires_reset_high;
	int gpio_direction_error;
	int bus_calls;
	int recv_failures;
	int allocation_fail_after;
	int allocations;
	int firmware_error;
	int firmware_requests;
	int firmware_releases;
	int work_cancels;
	int timer_cancels;
	int task_refs;
	int task_stops;
	int zlog_unregisters;
	int flash_erase_commands;
	int boot_status_override;
	int block_writes;
	int short_block_write;
	int fail_flash_register;
	int fail_flash_register_enabled;
	int checksum_after_erase;
	int scheduled_work;
	int gpio_requests;
	int irq_requests;
	int irq_frees;
	int led_register_error;
	int sysfs_error;
	int proc_error;
	int add_driver_error;
	int add_driver_calls;
	int del_driver_calls;
	int zlog_records;
	int zlog_notifications;
	int fortify_panics;
	int last_reg;
	u8 registers[256];
	const struct firmware *firmware;
};

static struct host_state host;
static struct gpio_desc gpio_descs[64];
static struct pinctrl host_pinctrl;
static struct pinctrl_state host_default_state;
static struct pinctrl_state host_sleep_state;
static struct proc_dir_entry host_proc_entry;
static struct task_struct host_task;
static struct device host_led_device;

#define CHECK(condition) do { \
	if (!(condition)) { \
		fprintf(stderr, "FAIL %s:%d: %s\n", __func__, __LINE__, #condition); \
		host.failures++; \
	} \
} while (0)

static void host_reset(void)
{
	int failures = host.failures;

	memset(&host, 0, sizeof(host));
	host.failures = failures;
	host.allocation_fail_after = -1;
	host.registers[1] = 118;
	host.registers[0] = 24;
	memset(gpio_descs, 0, sizeof(gpio_descs));
}

void host_log(const char *format, ...)
{
	(void)format;
}

void host_fortify_panic(int write, size_t available, size_t wanted)
{
	(void)write;
	(void)available;
	(void)wanted;
	host.fortify_panics++;
}

void *host_kmalloc(size_t size)
{
	if (host.allocation_fail_after >= 0 &&
	    host.allocations++ >= host.allocation_fail_after)
		return NULL;
	return malloc(size);
}

void *host_kcalloc(size_t count, size_t size)
{
	if (host.allocation_fail_after >= 0 &&
	    host.allocations++ >= host.allocation_fail_after)
		return NULL;
	return calloc(count, size);
}

void host_kfree(const void *pointer)
{
	free((void *)pointer);
}

int i2c_master_send(struct i2c_client *client, const void *buffer, int count)
{
	const u8 *bytes = buffer;
	(void)client;
	host.bus_calls++;
	if (host.bus_requires_reset_high && !gpio_descs[7].value)
		return -EIO;
#ifdef ZTE_LED_THREADED_TEST
	if (race_io_lock && count > 2 && bytes[0] == 35) {
		pthread_mutex_lock(&race_lock);
		flash_bus_entered = true;
		pthread_cond_broadcast(&race_cond);
		while (!flash_bus_released)
			pthread_cond_wait(&race_cond, &race_lock);
		pthread_mutex_unlock(&race_lock);
	}
#endif
	if (count == 2 && host.fail_flash_register_enabled &&
	    bytes[0] == host.fail_flash_register) {
		host.fail_flash_register_enabled = 0;
		return -EIO;
	}
	if (count > 2 && bytes[0] == 35) {
		host.block_writes++;
		if (host.short_block_write == host.block_writes)
			return count - 1;
	}
	if (host.send_failures > 0) {
		host.send_failures--;
		return -EIO;
	}
	if (count > 0)
		host.last_reg = bytes[0];
	if (count == 2 && bytes[0] == 48 && bytes[1] == 3)
		host.flash_erase_commands++;
	if (count == 2 && !(bytes[0] == 1 && bytes[1] == 85))
		host.registers[bytes[0]] = bytes[1];
	return count;
}

int i2c_master_recv(struct i2c_client *client, void *buffer, int count)
{
	(void)client;
	host.bus_calls++;
	if (host.bus_requires_reset_high && !gpio_descs[7].value)
		return -EIO;
	if (host.recv_failures > 0) {
		host.recv_failures--;
		return -EIO;
	}
	if (count > 0) {
		if (host.boot_status_override && host.last_reg == 36)
			((u8 *)buffer)[0] = 5;
		else if (host.checksum_after_erase && host.flash_erase_commands &&
			 (host.last_reg == 37 || host.last_reg == 38))
			((u8 *)buffer)[0] = host.last_reg == 37
				? host.checksum_after_erase & 0xff : host.checksum_after_erase >> 8;
		else
			((u8 *)buffer)[0] = host.registers[host.last_reg & 0xff];
	}
	return count;
}

int i2c_transfer_buffer_flags(struct i2c_client *client, void *buffer,
			      unsigned short count, unsigned short flags)
{
	(void)flags;
	return i2c_master_recv(client, buffer, count);
}

int i2c_check_functionality(struct i2c_adapter *adapter, u32 functionality)
{
	(void)functionality;
	return adapter && adapter->functional;
}

void i2c_set_clientdata(struct i2c_client *client, void *data) { client->data = data; }
void *i2c_get_clientdata(struct i2c_client *client) { return client->data; }
int i2c_add_driver(struct i2c_driver *driver)
{
	(void)driver;
	host.add_driver_calls++;
	return host.add_driver_error;
}
void i2c_del_driver(struct i2c_driver *driver)
{
	(void)driver;
	host.del_driver_calls++;
}

struct gpio_desc *gpio_to_desc(unsigned int gpio)
{
	struct gpio_desc *desc = &gpio_descs[gpio % ARRAY_SIZE(gpio_descs)];
	desc->gpio = (int)gpio;
	return desc;
}
int gpio_is_valid(int gpio) { return gpio >= 0 && gpio < 1024; }
int gpiod_get_raw_value(struct gpio_desc *desc) { return desc->value; }
void gpiod_set_raw_value_cansleep(struct gpio_desc *desc, int value) { desc->value = value; }
int gpiod_direction_output_raw(struct gpio_desc *desc, int value)
{
	if (host.gpio_direction_error)
		return host.gpio_direction_error;
	desc->value = value;
	return 0;
}
int gpiod_to_irq(struct gpio_desc *desc) { return desc->gpio + 100; }
int devm_gpio_request_one(struct device *dev, unsigned int gpio,
			  unsigned long flags, const char *name)
{
	(void)dev;
	(void)gpio;
	(void)flags;
	(void)name;
	host.gpio_requests++;
	return 0;
}
int devm_request_threaded_irq(struct device *dev, unsigned int irq,
			      irq_handler_t handler, irq_handler_t thread_fn,
			      unsigned long flags, const char *name, void *data)
{
	(void)dev;
	(void)irq;
	(void)handler;
	(void)thread_fn;
	(void)flags;
	(void)name;
	(void)data;
	host.irq_requests++;
	return 0;
}
void devm_free_irq(struct device *dev, unsigned int irq, void *data)
{
	(void)dev;
	(void)irq;
	(void)data;
	host.irq_frees++;
}

struct pinctrl *devm_pinctrl_get(struct device *dev)
{
	(void)dev;
	return &host_pinctrl;
}
struct pinctrl_state *pinctrl_lookup_state(struct pinctrl *pinctrl, const char *name)
{
	(void)pinctrl;
	return strstr(name, "sleep") ? &host_sleep_state : &host_default_state;
}
int pinctrl_select_state(struct pinctrl *pinctrl, struct pinctrl_state *state)
{
	(void)pinctrl;
	(void)state;
	return 0;
}
void devm_pinctrl_put(struct pinctrl *pinctrl) { (void)pinctrl; }

struct device_node *of_get_next_child(const struct device_node *node,
				      struct device_node *previous)
{
	return previous ? NULL : (node ? node->child : NULL);
}
int of_property_read_string(const struct device_node *node, const char *name,
			    const char **value)
{
	if (!node || strcmp(name, "aw22xxx,name") || !node->led_name)
		return -EINVAL;
	*value = node->led_name;
	return 0;
}
int of_property_read_u32(const struct device_node *node, const char *name, u32 *value)
{
	if (!node)
		return -EINVAL;
	if (!strcmp(name, "aw22xxx,imax")) *value = node->imax;
	else if (!strcmp(name, "aw22xxx,brightness")) *value = node->brightness;
	else if (!strcmp(name, "aw22xxx,max_brightness")) *value = node->max_brightness;
	else if (!strcmp(name, "aw_drv_ver")) *value = node->aw_drv_ver;
	else if (!strcmp(name, "cfg_custom_en")) *value = node->cfg_custom_en;
	else return -EINVAL;
	return 0;
}
int of_get_named_gpio(const struct device_node *node, const char *name, int index)
{
	(void)index;
	if (!strcmp(name, "reset-gpio")) return node->reset_gpio;
	if (!strcmp(name, "irq-gpio")) return node->irq_gpio;
	if (!strcmp(name, "nubia_ver-gpio")) return node->nubia_ver_gpio;
	return -EINVAL;
}

int led_classdev_register_ext(struct device *parent, struct led_classdev *cdev,
			     const void *init_data)
{
	(void)parent;
	(void)init_data;
	if (host.led_register_error)
		return host.led_register_error;
	memset(&host_led_device, 0, sizeof(host_led_device));
	host_led_device.driver_data = cdev;
	host_led_device.kobj.dev = &host_led_device;
	cdev->dev = &host_led_device;
	return 0;
}
void led_classdev_unregister(struct led_classdev *cdev) { (void)cdev; }
int sysfs_create_group(struct kobject *kobject, const struct attribute_group *group)
{
	(void)kobject;
	(void)group;
	return host.sysfs_error;
}
void sysfs_remove_group(struct kobject *kobject, const struct attribute_group *group)
{
	(void)kobject;
	(void)group;
}

int request_firmware(const struct firmware **firmware, const char *name,
		     struct device *device)
{
	(void)name;
	(void)device;
	host.firmware_requests++;
#ifdef ZTE_LED_THREADED_TEST
	if (race_work) {
		pthread_mutex_lock(&race_lock);
		request_entered = true;
		pthread_cond_broadcast(&race_cond);
		while (!request_released)
			pthread_cond_wait(&race_cond, &race_lock);
		pthread_mutex_unlock(&race_lock);
	}
#endif
	if (host.firmware_error)
		return host.firmware_error;
	*firmware = host.firmware;
	return 0;
}
void release_firmware(const struct firmware *firmware)
{
	(void)firmware;
	host.firmware_releases++;
}

void msleep(unsigned int milliseconds) { (void)milliseconds; }
void usleep_range(unsigned int minimum, unsigned int maximum)
{ (void)minimum; (void)maximum; }
int schedule_work(struct work_struct *work)
{
	work->pending = 1;
	host.scheduled_work++;
	return 1;
}
int cancel_work_sync(struct work_struct *work)
{
	int pending = work->pending;
#ifdef ZTE_LED_THREADED_TEST
	if (work == race_work) {
		pthread_mutex_lock(&race_lock);
		cancel_entered = true;
		pthread_cond_broadcast(&race_cond);
		while (!worker_done)
			pthread_cond_wait(&race_cond, &race_lock);
		pthread_mutex_unlock(&race_lock);
	}
#endif
	work->pending = 0;
	host.work_cancels++;
	return pending;
}
void hrtimer_init(struct hrtimer *timer, int clock_id, int mode)
{ (void)clock_id; (void)mode; memset(timer, 0, sizeof(*timer)); }
int hrtimer_start(struct hrtimer *timer, long long expires, int mode)
{ (void)expires; (void)mode; timer->active = 1; return 0; }
int hrtimer_cancel(struct hrtimer *timer)
{
	int active = timer->active;
	timer->active = 0;
	host.timer_cancels++;
	return active;
}
long long ns_to_ktime(long long nanoseconds) { return nanoseconds; }
long long ktime_set(long seconds, unsigned long nanoseconds)
{ return seconds * 1000000000LL + (long long)nanoseconds; }

struct task_struct *kthread_create(int (*thread_function)(void *), void *data,
				   const char *name)
{
	(void)thread_function;
	(void)data;
	(void)name;
	host_task.running = 0;
	return &host_task;
}
int wake_up_process(struct task_struct *task) { task->running = 1; return 1; }
bool kthread_should_stop(void) { return false; }
int kthread_stop(struct task_struct *task)
{ task->running = 0; host.task_stops++; return 0; }
void get_task_struct(struct task_struct *task)
{ (void)task; host.task_refs++; }
void put_task_struct(struct task_struct *task)
{ (void)task; host.task_refs--; }

struct proc_dir_entry *proc_create(const char *name, unsigned short mode,
				   struct proc_dir_entry *parent,
				   const struct proc_ops *operations)
{
	(void)name;
	(void)mode;
	(void)parent;
	(void)operations;
	return host.proc_error ? NULL : &host_proc_entry;
}
void remove_proc_entry(const char *name, struct proc_dir_entry *parent)
{ (void)name; (void)parent; }
ssize_t simple_read_from_buffer(void *to, size_t count, loff_t *position,
				const void *from, size_t available)
{
	size_t copied;
	if (*position >= (loff_t)available)
		return 0;
	copied = available - (size_t)*position;
	if (copied > count)
		copied = count;
	memcpy(to, (const u8 *)from + *position, copied);
	*position += (loff_t)copied;
	return (ssize_t)copied;
}

#ifdef ZTE_LED_REBUILT_ZLOG_API
struct zlog_client *zlog_register_client(struct zlog_mod_info *module_info)
{ (void)module_info; return (struct zlog_client *)&host; }
void zlog_unregister_client(struct zlog_client *client)
{ (void)client; host.zlog_unregisters++; }
int zlog_client_record(struct zlog_client *client, const char *format, ...)
{ (void)client; (void)format; host.zlog_records++; return 0; }
void zlog_client_notify(struct zlog_client *client, int event)
{ (void)client; (void)event; host.zlog_notifications++; }
#else
void *zlog_register_client(struct zlog_module_info *module_info)
{ (void)module_info; return &host; }
void zlog_unregister_client(void *client)
{ (void)client; host.zlog_unregisters++; }
void zlog_client_record(void *client, const char *format, ...)
{ (void)client; (void)format; host.zlog_records++; }
void zlog_client_notify(void *client, u32 event)
{ (void)client; (void)event; host.zlog_notifications++; }

#endif

static void init_aw(struct aw22xxx *aw, struct i2c_client *client)
{
	memset(aw, 0, sizeof(*aw));
	aw->i2c = client;
	aw->dev = &client->dev;
	aw->reset_gpio = 7;
	aw->irq_gpio = 8;
	aw->imax = 3;
	aw->container_update_state = 2;
	aw->cdev.dev = &host_led_device;
	host_led_device.driver_data = &aw->cdev;
	host_led_device.kobj.dev = &host_led_device;
	mutex_init(&aw->cfg_lock);
	mutex_init(&aw->play_lock);
	mutex_init(&aw->io_lock);
	aw22xxx_async_init(aw);
}

static void test_i2c_hardware_irq(void)
{
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;
	u8 value = 0;

	host_reset();
	init_aw(&aw, &client);
	CHECK(aw22xxx_i2c_write(&aw, 5, 9) == 2);
	CHECK(host.registers[5] == 9);
	host.send_failures = 1;
	CHECK(aw22xxx_i2c_write(&aw, 6, 10) == 2);
	host.send_failures = 2;
	CHECK(aw22xxx_i2c_write(&aw, 7, 11) < 0);
	host.registers[3] = 0x5a;
	CHECK(aw22xxx_i2c_read(&aw, 3, &value) == 1 && value == 0x5a);
	host.send_failures = 1;
	CHECK(aw22xxx_i2c_read(&aw, 3, &value) == 1);
	host.recv_failures = 1;
	CHECK(aw22xxx_i2c_read(&aw, 3, &value) == 1);
	CHECK(aw22xxx_hw_reset(&aw) == 0);
	aw.reset_gpio = UINT32_MAX;
	CHECK(aw22xxx_hw_reset(&aw) == -EINVAL);
	aw.reset_gpio = 7;
	host.registers[1] = 118;
	host.registers[0] = 24;
	CHECK(aw22xxx_read_chipid(&aw) == 0 && aw.chip_type == 1);
	host.registers[0] = 39;
	CHECK(aw22xxx_read_chipid(&aw) == 0 && aw.chip_type == 2);
	host.registers[0] = 99;
	CHECK(aw22xxx_read_chipid(&aw) == -EINVAL);
	CHECK(aw22xxx_led_imax_cfg(&aw) == 0 && aw.imax == 7);
	CHECK(aw22xxx_interrupt_setup(&aw) >= 0);
	host.registers[10] = 0x10;
	aw.zlog_client = (void *)&host;
	CHECK(aw22xxx_irq(108, &aw) == IRQ_HANDLED);
	CHECK(aw.recover_work.pending && host.zlog_notifications == 1);
	host.registers[10] = 0x11;
	aw.effect = 4;
	CHECK(aw22xxx_irq_v15(108, &aw) == IRQ_HANDLED);
	CHECK(aw.cfg_work.pending);
	aw.imax = 3;
	CHECK(aw22xxx_led_init(&aw) == 0);
	aw.imax = 13;
	CHECK(aw22xxx_led_init(&aw) == -EINVAL);
	CHECK(aw22xxx_init_cfg_update_array(&aw) == 0);
}

static void set_test_fw_checksum(u8 *data, size_t size)
{
	u16 sum = 0;
	size_t i;

	for (i = 2; i < size; i++)
		sum += data[i];
	data[0] = sum >> 8;
	data[1] = sum & 0xff;
}

static void test_firmware_bounds(void)
{
	u8 data[44] = { 0 };
	struct firmware fw = { sizeof(data), data };
	struct aw22xxx aw = { 0 };
	u32 fields[4];

	host_reset();
	mutex_init(&aw.io_lock);
	CHECK(aw22xxx_parse_fw(NULL, fields) == -EINVAL);
	fw.size = 1;
	CHECK(aw22xxx_parse_fw(&fw, fields) == -EINVAL);
	fw.size = 39;
	CHECK(aw22xxx_parse_fw(&fw, fields) == -EINVAL);
	fw.size = sizeof(data);
	data[27] = 0x12;
	data[28] = 0x34;
	data[29] = 0x56;
	data[30] = 0x78;
	data[34] = 0xab;
	data[35] = 0xcd;
	data[36] = 0x42;
	data[39] = 4;
	data[40] = 0x11;
	data[41] = 0x22;
	data[42] = 0x33;
	data[43] = 0x44;
	set_test_fw_checksum(data, sizeof(data));
	CHECK(aw22xxx_parse_fw(&fw, fields) == 0);
	CHECK(fields[0] == 4 && fields[1] == 0x12345678 &&
	      fields[2] == 0xabcd && fields[3] == 0x42);
	data[39] = 5;
	set_test_fw_checksum(data, sizeof(data));
	CHECK(aw22xxx_parse_fw(&fw, fields) == -EINVAL);
	aw.container_update_state = 1;
	aw22xxx_fw_loaded(&fw, &aw);
	CHECK(aw.container_update_state == 3 && host.firmware_releases == 1);
	data[39] = 4;
	set_test_fw_checksum(data, sizeof(data));
	data[0] ^= 1;
	CHECK(aw22xxx_parse_fw(&fw, fields) == -EINVAL);
}

/* Optional local vendor image validation. The image is never written or embedded. */
static void test_external_firmware(void)
{
	const char *path = getenv("ZTE_LED_FIRMWARE_FILE");
	struct firmware fw;
	u8 *data;
	u32 fields[4];
	long size;
	FILE *file;

	if (!path)
		return;
	file = fopen(path, "rb");
	CHECK(file != NULL);
	if (!file)
		return;
	if (fseek(file, 0, SEEK_END) || (size = ftell(file)) < 40 ||
	    size > 16 * 1024 * 1024 || fseek(file, 0, SEEK_SET)) {
		CHECK(false);
		fclose(file);
		return;
	}
	data = malloc(size);
	CHECK(data != NULL);
	if (!data) {
		fclose(file);
		return;
	}
	if (fread(data, 1, size, file) != (size_t)size) {
		CHECK(false);
		fclose(file);
		free(data);
		return;
	}
	fclose(file);
	fw.data = data;
	fw.size = size;
	CHECK(aw22xxx_parse_fw(&fw, fields) == 0);
	data[size - 1] ^= 1;
	CHECK(aw22xxx_parse_fw(&fw, fields) == -EINVAL);
	free(data);
}

static void test_configuration_policy(void)
{
	u8 normal[] = { 255, 0, 2, 1, 4, 3, 11, 7 };
	u8 unsafe[] = { 255, 0, 2, 1, 48, 3 };
	struct firmware fw = { sizeof(normal), normal };
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;

	host_reset();
	init_aw(&aw, &client);
	allow_firmware_flash = false;
	CHECK(aw22xxx_cfg_valid(&fw));
	CHECK(aw22xxx_cfg_loaded(&fw, &aw) == 0);
	fw.data = unsafe;
	fw.size = sizeof(unsafe);
	CHECK(!aw22xxx_cfg_valid(&fw));
	host.registers[2] = 0x55;
	CHECK(aw22xxx_cfg_loaded(&fw, &aw) == -EINVAL);
	CHECK(host.registers[2] == 0x55 && host.flash_erase_commands == 0);
	fw.size--;
	CHECK(!aw22xxx_cfg_valid(&fw));
}

static void test_external_configurations(void)
{
	const char *path = getenv("ZTE_LED_CONFIG_DIR");
	struct dirent *entry;
	DIR *dir;
	int count = 0;

	if (!path)
		return;
	dir = opendir(path);
	CHECK(dir != NULL);
	if (!dir)
		return;
	while ((entry = readdir(dir))) {
		char name[4096];
		struct firmware fw;
		u8 *data;
		long size;
		FILE *file;
		if (entry->d_name[0] == '.' || !strcmp(entry->d_name, "aw22xxx_fw.bin"))
			continue;
		if (snprintf(name, sizeof(name), "%s/%s", path, entry->d_name) >= (int)sizeof(name)) {
			CHECK(false);
			continue;
		}
		file = fopen(name, "rb");
		if (!file) { CHECK(false); continue; }
		if (fseek(file, 0, SEEK_END) || (size = ftell(file)) < 2 ||
		    size > 1024 * 1024 || fseek(file, 0, SEEK_SET)) {
			CHECK(false);
			fclose(file);
			continue;
		}
		data = malloc(size);
		if (!data) { CHECK(false); fclose(file); continue; }
		if (fread(data, 1, size, file) != (size_t)size) {
			CHECK(false);
		} else {
			fw.data = data;
			fw.size = size;
			CHECK(aw22xxx_cfg_valid(&fw));
			count++;
		}
		free(data);
		fclose(file);
	}
	closedir(dir);
	CHECK(count > 0);
}

static void test_flash_policy(void)
{
	u8 data[44] = { 0 };
	struct firmware fw = { sizeof(data), data };
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;

	host_reset();
	init_aw(&aw, &client);
	data[34] = 0xab;
	data[35] = 0xcd;
	data[39] = 4;
	set_test_fw_checksum(data, sizeof(data));
	allow_firmware_flash = false;
	/* Unexpected bootloader status must never trigger an erase. */
	allow_firmware_flash = true;
	aw22xxx_fw_loaded(&fw, &aw);
	CHECK(aw.container_update_state == 3 && host.flash_erase_commands == 0);
	host.boot_status_override = 1;
	allow_firmware_flash = false;
	aw22xxx_fw_loaded(&fw, &aw);
	CHECK(aw.container_update_state == 3 && host.flash_erase_commands == 0);

	/* A matching controller is accepted without erasing it. */
	host.registers[37] = 0xcd;
	host.registers[38] = 0xab;
	host.firmware = &fw;
	aw22xxx_fw_work_routine(&aw.fw_work);
	CHECK(host.firmware_requests == 1);
	CHECK(aw.container_update_state == 2 && host.flash_erase_commands == 0);

	/* Bus errors must stop programming even with the test opt-in set. */
	host.registers[37] = 0;
	host.registers[38] = 0;
	allow_firmware_flash = true;
	host.send_failures = 2;
	aw22xxx_fw_loaded(&fw, &aw);
	CHECK(aw.container_update_state == 3 && host.flash_erase_commands == 0);

	/* A failed flash setup write stops the sequence before erase. */
	host.fail_flash_register = 128;
	host.fail_flash_register_enabled = 1;
	aw22xxx_fw_loaded(&fw, &aw);
	CHECK(aw.container_update_state == 3 && host.flash_erase_commands == 0);

	/* Exercise the explicit opt-in only against the simulated I2C bus. */
	host.checksum_after_erase = 0xabcd;
	aw22xxx_fw_loaded(&fw, &aw);
	CHECK(aw.container_update_state == 2 && host.flash_erase_commands > 0);
	allow_firmware_flash = false;
}

static void test_flash_partial_transfer(void)
{
	u8 data[300] = { 0 };
	struct firmware fw = { sizeof(data), data };
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;

	host_reset();
	init_aw(&aw, &client);
	data[34] = 0xab;
	data[35] = 0xcd;
	data[38] = 1;
	data[39] = 4;
	set_test_fw_checksum(data, sizeof(data));
	host.boot_status_override = 1;
	host.short_block_write = 2;
	allow_firmware_flash = true;
	aw22xxx_fw_loaded(&fw, &aw);
	CHECK(aw.container_update_state == 3 && host.flash_erase_commands > 0);
	CHECK(host.block_writes == 2);
	allow_firmware_flash = false;
}

static void test_parameter_page_limit(void)
{
	struct {
		char page[PAGE_SIZE];
		unsigned char guard[16];
	} output;
	ssize_t count;
	size_t i;

	memset(&output, 0x5a, sizeof(output));
	write_idx = 1000;
	for (i = 0; i < ARRAY_SIZE(user_para_data); i++)
		user_para_data[i] = -2147483647;
	count = aw22xxx_para_show(NULL, NULL, output.page);
	CHECK(count > 0 && count < PAGE_SIZE);
	CHECK(output.page[count] == '\0');
	for (i = 0; i < sizeof(output.guard); i++)
		CHECK(output.guard[i] == 0x5a);
	write_idx = 0;
}

/* Reproduce the probe's reset-low state and a bus that only responds when awake. */
static void test_firmware_wakes_controller(void)
{
	u8 data[44] = { 0 };
	struct firmware fw = { sizeof(data), data };
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;

	host_reset();
	init_aw(&aw, &client);
	data[34] = 0xab;
	data[35] = 0xcd;
	data[39] = 4;
	set_test_fw_checksum(data, sizeof(data));
	host.boot_status_override = 1;
	host.registers[37] = 0xcd;
	host.registers[38] = 0xab;
	host.bus_requires_reset_high = 1;
	allow_firmware_flash = false;
	CHECK(gpio_to_desc(7)->value == 0);
	aw22xxx_fw_loaded(&fw, &aw);
	CHECK(gpio_to_desc(7)->value == 1);
	CHECK(aw.container_update_state == 2 && host.flash_erase_commands == 0);

	host_reset();
	init_aw(&aw, &client);
	host.bus_requires_reset_high = 1;
	host.gpio_direction_error = -EIO;
	aw22xxx_fw_loaded(&fw, &aw);
	CHECK(aw.container_update_state == 3);
	CHECK(host.bus_calls == 0 && host.flash_erase_commands == 0);
}

static void test_firmware_and_configuration(void)
{
	static const u8 cfg_data[] = { 255, 1, 16, 0xaa, 17, 0xbb, 255, 0, 2, 1 };
	static const u8 invalid_fw_data[] = { 0, 1, 2, 3 };
	static const struct firmware cfg_fw = { sizeof(cfg_data), cfg_data };
	static const struct firmware invalid_fw = { sizeof(invalid_fw_data), invalid_fw_data };
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;

	host_reset();
	init_aw(&aw, &client);
	allow_firmware_flash = true;
	CHECK(aw22xxx_get_fwname(4) == 0 && !strcmp(aw22xxx_dyn_name, "lamps_init.bin"));
	CHECK(aw22xxx_get_fwname(0x01002003) == 0);
	CHECK(aw22xxx_get_fwname(0x02002003) == 0);
	CHECK(aw22xxx_get_fwname(0x03002003) == 0);
	CHECK(aw22xxx_get_fwname(0xff000000) == -EINVAL);
	aw.cfg_custom_en = 0;
	aw.rgb_val[0] = 0x112233;
	aw.imax = 2;
	aw22xxx_cfg_loaded(&cfg_fw, &aw);
	CHECK(host.registers[16] == 0x11 && host.firmware_releases == 1);
	aw22xxx_cfg_loaded(NULL, &aw);
	CHECK(host.firmware_releases == 2);
	host.firmware = &invalid_fw;
	aw22xxx_fw_loaded(&invalid_fw, &aw);
	aw22xxx_fw_loaded(NULL, &aw);
	CHECK(host.firmware_releases >= 4 && aw.container_update_state == 3);
	aw.container_update_state = 2;
	host.firmware = &cfg_fw;
	strcpy(aw22xxx_dyn_name, "cfg.bin");
	CHECK(aw22xxx_cfg_update_wait_from_dyn_name(&aw) == 0);
	aw.container_update_state = 0;
	CHECK(aw22xxx_cfg_update_wait_from_dyn_name(&aw) == -EINVAL);
	aw.container_update_state = 2;
	CHECK(aw22xxx_set_cfg_run_state(0x01000000) == 0);
	CHECK(aw22xxx_set_cfg_run_state(0x03002000) == 0);
	aw.effect = 4;
	aw.cfg_custom_en = 1;
	host.firmware = &cfg_fw;
	aw22xxx_cfg_recover_update_wait(&aw);
	CHECK(aw.task_irq == 1);
	allow_firmware_flash = false;
}

static void test_work_timer_and_pattern(void)
{
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;
	u8 pattern[25] = { 0 };

	host_reset();
	init_aw(&aw, &client);
	aw.cdev.brightness = LED_FULL;
	aw22xxx_brightness_work(&aw.brightness_work);
	aw.task0 = 0x41;
	aw.task1 = 2;
	aw22xxx_task_work(&aw.task_work);
	host.firmware_error = -ENOENT;
	aw22xxx_fw_work_routine(&aw.fw_work);
	CHECK(aw.container_update_state == 3 && host.firmware_requests == 1);
	aw.container_update_state = 2;
	aw.effect = 2;
	aw22xxx_cfg_work_routine(&aw.cfg_work);
	CHECK(host.firmware_requests == 2);
	host.firmware_error = 0;
	lamp_effect = 4;
	fan_effect = 2;
	aw22xxx_recover_work_routine(&aw.recover_work);
	CHECK(aw.effect == 2);
	CHECK(aw22xxx_fw_timer_func(&aw.timer) == HRTIMER_NORESTART);
	aw22xxx_fw_init(&aw);
	CHECK(aw.timer.active && aw.timer.function == aw22xxx_fw_timer_func);
	for (int i = 0; i < 25; i++) pattern[i] = (u8)i;
	CHECK(aw22xxx_set_breath_data(&aw, pattern) == 0 && duration == 24);
	memcpy(user_para_data, pattern, sizeof(pattern));
	write_idx = 1;
	read_idx = 0;
	aw.play_running = true;
	CHECK(aw22xxx_play(&aw) == 0 && !aw.play_running);
}

static void test_sysfs_and_proc(void)
{
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;
	char buffer[PAGE_SIZE] = { 0 };
	char id_buffer[32] = { 0 };
	loff_t position = 0;
	const char *values = "1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25";

	host_reset();
	init_aw(&aw, &client);
	aw.effect = 4;
	CHECK(aw22xxx_cfg_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_cfg_store(&host_led_device, NULL, "3", 1) == 1);
	CHECK(aw22xxx_effect_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_effect_store(&host_led_device, NULL, "4", 1) == 1);
	CHECK(aw22xxx_fw_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_fw_store(&host_led_device, NULL, "1", 1) == 1);
	CHECK(aw22xxx_hwen_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_hwen_store(&host_led_device, NULL, "1", 1) == 1);
	CHECK(aw22xxx_imax_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_imax_store(&host_led_device, NULL, "2", 1) == 1);
	write_idx = 0;
	CHECK(aw22xxx_para_store(&host_led_device, NULL, values, strlen(values)) == (ssize_t)strlen(values));
	CHECK(aw22xxx_para_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_reg_store(&host_led_device, NULL, "20 aa", 5) == -EPERM);
	allow_firmware_flash = true;
	CHECK(aw22xxx_reg_store(&host_led_device, NULL, "20 aa", 5) == 5);
	allow_firmware_flash = false;
	CHECK(aw22xxx_reg_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_rgb_store(&host_led_device, NULL, "2 112233", 8) == 8);
	CHECK(aw22xxx_rgb_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_task0_store(&host_led_device, NULL, "41", 2) == 2);
	CHECK(aw22xxx_task0_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_task1_store(&host_led_device, NULL, "2", 1) == 1);
	CHECK(aw22xxx_task1_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_task_irq_store(&host_led_device, NULL, "7", 1) == 1);
	CHECK(aw22xxx_task_irq_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_multi_breath_pattern_show(&host_led_device, NULL, buffer) > 0);
	CHECK(aw22xxx_multi_breath_pattern_store(&host_led_device, NULL, "0", 1) == 1);
	strcpy(g_chip_id.text, "aw22118");
	CHECK(get_aw22xxx_id(NULL, id_buffer, sizeof(id_buffer), &position) == 7);
	CHECK(!memcmp(id_buffer, "aw22118", 7));
	CHECK(aw22xxx_create_proc_entry() == 0);
	host.proc_error = 1;
	CHECK(aw22xxx_create_proc_entry() == -ENOMEM);
}

static void test_parse_probe_lifecycle(void)
{
	struct device_node child = {
		.led_name = "aw22xxx-test", .imax = 3, .brightness = 5,
		.max_brightness = 255,
	};
	struct device_node root = {
		.child = &child, .aw_drv_ver = 11, .cfg_custom_en = 1,
		.reset_gpio = 7, .irq_gpio = 8, .nubia_ver_gpio = 9,
	};
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;

	host_reset();
	client.dev.of_node = &root;
	client.dev.kobj.dev = &client.dev;
	init_aw(&aw, &client);
	CHECK(aw22xxx_parse_led_cdev(&aw, &root) == 0);
	CHECK(aw.cdev.brightness_set == aw22xxx_set_brightness);
	aw22xxx_set_brightness(&aw.cdev, LED_FULL);
	CHECK(aw.brightness_work.pending);
	CHECK(aw22xxx_i2c_probe(&client) == 0);
	CHECK(client.data != NULL && host.irq_requests == 1);
	if (client.data)
		aw22xxx_i2c_remove(&client);
	CHECK(client.data == NULL && host.irq_frees == 1);
	CHECK(host.work_cancels == 5 && host.timer_cancels == 1);
	CHECK(host.zlog_unregisters == 1);
	host_reset();
	host.sysfs_error = -EIO;
	CHECK(aw22xxx_i2c_probe(&client) == -EIO);
	CHECK(client.data == NULL && host.irq_frees == 1);
	CHECK(host.work_cancels == 5 && host.timer_cancels == 1);
	host_reset();
	adapter.functional = 0;
	CHECK(aw22xxx_i2c_probe(&client) == -EIO);
	CHECK(init_module() == 0 && host.add_driver_calls == 1);
	cleanup_module();
	CHECK(host.del_driver_calls == 1);
}

static void test_play_shutdown(void)
{
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;

	host_reset();
	init_aw(&aw, &client);
	write_idx = 1;
	CHECK(aw22xxx_multi_breath_pattern_store(&host_led_device, NULL, "1", 1) == 1);
	CHECK(aw.play_task && aw.play_running && host.task_refs == 1);
	aw.fw_work.pending = 1;
	aw.cfg_work.pending = 1;
	aw22xxx_fw_init(&aw);
	aw22xxx_quiesce(&aw);
	CHECK(!aw.play_task && !aw.play_running && host.task_refs == 0);
	CHECK(host.task_stops == 1 && !aw.timer.active);
	CHECK(!aw.fw_work.pending && !aw.cfg_work.pending && host.work_cancels == 5);
	write_idx = 0;
}

#ifdef ZTE_LED_THREADED_TEST
static void *run_firmware_worker(void *data)
{
	aw22xxx_fw_work_routine(data);
	pthread_mutex_lock(&race_lock);
	worker_done = true;
	pthread_cond_broadcast(&race_cond);
	pthread_mutex_unlock(&race_lock);
	return NULL;
}

static void *run_quiesce(void *data)
{
	aw22xxx_quiesce(data);
	pthread_mutex_lock(&race_lock);
	removed = true;
	pthread_cond_broadcast(&race_cond);
	pthread_mutex_unlock(&race_lock);
	return NULL;
}

static void test_remove_waits_for_firmware(void)
{
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;
	pthread_t worker, remover;

	host_reset();
	init_aw(&aw, &client);
	host.firmware_error = -ENOENT;
	race_work = &aw.fw_work;
	if (pthread_create(&worker, NULL, run_firmware_worker, race_work))
		abort();
	pthread_mutex_lock(&race_lock);
	while (!request_entered)
		pthread_cond_wait(&race_cond, &race_lock);
	pthread_mutex_unlock(&race_lock);
	if (pthread_create(&remover, NULL, run_quiesce, &aw))
		abort();
	pthread_mutex_lock(&race_lock);
	while (!cancel_entered)
		pthread_cond_wait(&race_cond, &race_lock);
	CHECK(!removed && !worker_done);
	request_released = true;
	pthread_cond_broadcast(&race_cond);
	pthread_mutex_unlock(&race_lock);
	pthread_join(worker, NULL);
	pthread_join(remover, NULL);
	CHECK(removed && worker_done && aw.container_update_state == 3);
	race_work = NULL;
}

struct flash_thread_args {
	struct aw22xxx *aw;
	const struct firmware *fw;
};

static void *run_flash(void *data)
{
	struct flash_thread_args *args = data;

	aw22xxx_fw_loaded(args->fw, args->aw);
	return NULL;
}

static void *run_competing_write(void *data)
{
	aw22xxx_i2c_write(data, 0x60, 0x7a);
	pthread_mutex_lock(&race_lock);
	io_done = true;
	pthread_cond_broadcast(&race_cond);
	pthread_mutex_unlock(&race_lock);
	return NULL;
}

static void *run_competing_reset(void *data)
{
	aw22xxx_hw_reset(data);
	pthread_mutex_lock(&race_lock);
	reset_done = true;
	pthread_cond_broadcast(&race_cond);
	pthread_mutex_unlock(&race_lock);
	return NULL;
}

static void test_flash_excludes_other_io(void)
{
	u8 data[44] = { 0 };
	struct firmware fw = { sizeof(data), data };
	struct i2c_adapter adapter = { .functional = 1 };
	struct i2c_client client = { .adapter = &adapter };
	struct aw22xxx aw;
	struct flash_thread_args args = { &aw, &fw };
	pthread_t flash, writer, resetter;

	host_reset();
	init_aw(&aw, &client);
	data[34] = 0xab;
	data[35] = 0xcd;
	data[39] = 4;
	set_test_fw_checksum(data, sizeof(data));
	host.boot_status_override = 1;
	host.checksum_after_erase = 0xabcd;
	allow_firmware_flash = true;
	race_io_lock = &aw.io_lock;
	if (pthread_create(&flash, NULL, run_flash, &args))
		abort();
	pthread_mutex_lock(&race_lock);
	while (!flash_bus_entered)
		pthread_cond_wait(&race_cond, &race_lock);
	watch_io_lock = true;
	pthread_mutex_unlock(&race_lock);
	if (pthread_create(&writer, NULL, run_competing_write, &aw))
		abort();
	if (pthread_create(&resetter, NULL, run_competing_reset, &aw))
		abort();
	pthread_mutex_lock(&race_lock);
	while (io_attempted < 2)
		pthread_cond_wait(&race_cond, &race_lock);
	CHECK(!io_done && !reset_done);
	flash_bus_released = true;
	pthread_cond_broadcast(&race_cond);
	pthread_mutex_unlock(&race_lock);
	pthread_join(flash, NULL);
	pthread_join(writer, NULL);
	pthread_join(resetter, NULL);
	CHECK(io_done && reset_done && aw.container_update_state == 2);
	CHECK(host.registers[0x60] == 0x7a);
	race_io_lock = NULL;
	watch_io_lock = false;
	allow_firmware_flash = false;
}
#endif

int main(void)
{
	test_i2c_hardware_irq();
	test_firmware_bounds();
	test_firmware_wakes_controller();
	test_external_firmware();
	test_configuration_policy();
	test_external_configurations();
	test_flash_policy();
	test_flash_partial_transfer();
	test_parameter_page_limit();
	test_firmware_and_configuration();
	test_work_timer_and_pattern();
	test_sysfs_and_proc();
	test_parse_probe_lifecycle();
	test_play_shutdown();
#ifdef ZTE_LED_THREADED_TEST
	test_remove_waits_for_firmware();
	test_flash_excludes_other_io();
#endif
	if (host.failures)
		return 1;
	puts("PASS zte_led host tests");
	return 0;
}
