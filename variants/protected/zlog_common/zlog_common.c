// SPDX-License-Identifier: GPL-2.0-only
#ifndef ZLOG_COMMON_HOST_TEST
#include <linux/bitops.h>
#include <linux/errno.h>
#include <linux/init.h>
#include <linux/kernel.h>
#include <linux/module.h>
#include <linux/rtc.h>
#include <linux/slab.h>
#include <linux/srcu.h>
#include <linux/time.h>
#include <linux/uaccess.h>
#endif

#include "zlog_common_protected.h"

#define ZLOG_FLAG_UNREGISTER 0
#define ZLOG_FLAG_REGISTERED 1
#define ZLOG_FLAG_RECORD 2
#define ZLOG_FLAG_NOTIFY 3
#define ZLOG_WORK_DELAY 0x32

extern ssize_t zlog_write_internal(const char *buffer, size_t count);

static struct zlog_server g_zlog_server;
static DEFINE_MUTEX(zlog_registry_lock);
/* A detached slot cannot be reused until its previous callbacks finish. */
DEFINE_STATIC_SRCU(zlog_callback_srcu);
static bool zlog_retiring[ZLOG_CLIENT_MAX];

static void zlog_handle_work(struct work_struct *work);
static noinline int __init zlog_comm_create_ctrl_dev(void);

void zlog_client_notify(struct zlog_client *client, int error_no)
{
	const char *message;

	if (!g_zlog_server.init_finished) {
		message = KERN_ERR "ZLOG_COMM: %s: %s g_zlog_server not init_finished\n";
	} else if (!client) {
		message = KERN_ERR "ZLOG_COMM: %s: %s no client to record\n";
	} else {
		mutex_lock(&client->client_lock);
		if (!client->initialized) {
			mutex_unlock(&client->client_lock);
			return;
		}
		client->error_no = error_no;
		set_bit(ZLOG_FLAG_NOTIFY, &client->buff_flag);
		mutex_unlock(&client->client_lock);
		cancel_delayed_work(&g_zlog_server.report_work);
		queue_delayed_work(g_zlog_server.workqueue,
				      &g_zlog_server.report_work, ZLOG_WORK_DELAY);
		return;
	}

	_printk(message, __func__, __func__);
}
EXPORT_SYMBOL(zlog_client_notify);

int zlog_client_record(struct zlog_client *client, const char *fmt, ...)
{
	va_list args;
	int written = 0;

	if (!g_zlog_server.init_finished) {
		pr_err("ZLOG_COMM: %s: %s g_zlog_server not init_finished\n",
		       __func__, __func__);
		return 0;
	}
	if (!client) {
		pr_err("ZLOG_COMM: %s: %s no client to record\n", __func__, __func__);
		return 0;
	}

	mutex_lock(&client->client_lock);
	if (!client->initialized || !client->dump_buff)
		goto out_unlock;
	if (client->used_size >= ZLOG_RECORD_SIZE) {
		pr_err("ZLOG_COMM: %s: %s no buffer to record\n",
		       __func__, __func__);
		goto out_unlock;
	}

	va_start(args, fmt);
	written = vsnprintf(client->dump_buff + client->used_size,
			    client->buff_size + ~client->used_size,
			    fmt, args);
	va_end(args);
	if (written < 0) {
		pr_err("ZLOG_COMM: %s: %s:record buffer failed\n",
		       __func__, __func__);
		goto out_unlock;
	}

	client->used_size += written;
	if (client->used_size >= client->buff_size)
		client->used_size = client->buff_size - 1;
	set_bit(ZLOG_FLAG_RECORD, &client->buff_flag);

out_unlock:
	mutex_unlock(&client->client_lock);
	return written;
}
EXPORT_SYMBOL(zlog_client_record);

static bool zlog_name_matches(const char *stored, const char *name, size_t limit)
{
	return !strncmp(stored, name ? name : "", limit);
}

static bool zlog_same_client(const struct zlog_client *client,
			     struct zlog_mod_info *module)
{
	return client->initialized && client->module_no == module->module_no &&
		zlog_name_matches(client->client_name, module->name, 31) &&
		zlog_name_matches(client->device_name, module->device_name, 31) &&
		zlog_name_matches(client->ic_name, module->ic_name, 63) &&
		zlog_name_matches(client->module_name, module->module_name, 31);
}

static __always_inline int
zlog_get_already_registered_client(struct zlog_mod_info *module)
{
	struct zlog_client *client;
	unsigned int i;
	int client_id = -1;

	for (i = 0; i < ZLOG_CLIENT_MAX; i++) {
		client = &g_zlog_server.client_list[i];
		mutex_lock(&client->client_lock);
		if (zlog_same_client(client, module)) {
			mutex_unlock(&client->client_lock);
			pr_err("ZLOG_COMM: %s: %s g_zlog_server module_no:%d client_name:%s already registered.\n",
			       "zlog_get_already_registered_client",
			       "zlog_get_already_registered_client", module->module_no,
			       module->name);
			client_id = i;
			break;
		}
		mutex_unlock(&client->client_lock);
	}
	return client_id;
}

static __always_inline int zlog_get_unused_client(void)
{
	struct zlog_client *client;
	unsigned int i;
	int client_id = -1;

	for (i = 0; i < ZLOG_CLIENT_MAX; i++) {
		client = &g_zlog_server.client_list[i];
		mutex_lock(&client->client_lock);
		if (!client->initialized && !zlog_retiring[i]) {
			mutex_unlock(&client->client_lock);
			client_id = i;
			break;
		}
		mutex_unlock(&client->client_lock);
	}
	return client_id;
}

static struct zlog_client *zlog_register_client_locked(struct zlog_mod_info *module)
{
	struct zlog_client *client;
	int client_id;

	if (!g_zlog_server.init_finished) {
		pr_err("ZLOG_COMM: %s: %s g_zlog_server not init_finished\n",
		       __func__, __func__);
		return NULL;
	}
	if (!module || !module->name) {
		pr_err("ZLOG_COMM: %s: mod_info clients is NULL\n", __func__);
		return NULL;
	}

	client_id = zlog_get_already_registered_client(module);
	if (client_id >= 0 && client_id < ZLOG_CLIENT_MAX) {
		client = &g_zlog_server.client_list[client_id];
		pr_info("ZLOG_COMM: %s: %s client client_id:%d already registered, return the registered client.\n",
			__func__, client->client_name, client->client_id);
		return client;
	}

	pr_info("ZLOG_COMM: %s: %s clients not registered, try to register.\n",
		__func__, module->name);
	client_id = zlog_get_unused_client();
	if (client_id < 0 || client_id >= ZLOG_CLIENT_MAX) {
		pr_err("ZLOG_COMM: %s: clients register failed, reach the upper limit %d\n",
		       __func__, ZLOG_CLIENT_MAX);
		return NULL;
	}

	client = &g_zlog_server.client_list[client_id];
	mutex_lock(&client->client_lock);
	client->dump_buff = kzalloc(ZLOG_RECORD_SIZE, GFP_KERNEL);
	if (!client->dump_buff) {
		pr_err("ZLOG_COMM: %s: kzalloc dump_buff failed!!\n", __func__);
		mutex_unlock(&client->client_lock);
		return NULL;
	}

	client->read_size = 0;
	client->used_size = 0;
	client->buff_size = ZLOG_RECORD_SIZE;
	client->error_no = 0;
	client->buff_flag = 0;
	strncpy(client->client_name, module->name, 31);
	client->client_name[31] = '\0';
	if (module->device_name) {
		strncpy(client->device_name, module->device_name, 31);
		client->device_name[31] = '\0';
	}
	if (module->ic_name) {
		strncpy(client->ic_name, module->ic_name, 63);
		client->ic_name[63] = '\0';
	}
	if (module->module_name) {
		strncpy(client->module_name, module->module_name, 31);
		client->module_name[31] = '\0';
	}
	client->client_id = client_id;
	client->module_no = module->module_no;
	client->cops = module->fops;
	client->initialized = true;
	set_bit(ZLOG_FLAG_REGISTERED, &client->buff_flag);
	mutex_unlock(&client->client_lock);

	pr_info("ZLOG_COMM: %s: client %s client_id:%d register success\n",
		__func__, client->client_name, client->client_id);
	return client;
}

struct zlog_client *zlog_register_client(struct zlog_mod_info *mod_info)
{
	struct zlog_client *client;

	mutex_lock(&zlog_registry_lock);
	client = zlog_register_client_locked(mod_info);
	mutex_unlock(&zlog_registry_lock);
	return client;
}
EXPORT_SYMBOL(zlog_register_client);

/* A distinct import prevents protected consumers using the stock provider. */
struct zlog_client *zlog_register_client_protected(struct zlog_mod_info *module)
{
	struct zlog_client *client = NULL;

	if (!module || !module->name)
		return NULL;
	mutex_lock(&zlog_registry_lock);
	/* A protected caller must never take ownership of an existing client. */
	if (zlog_get_already_registered_client(module) < 0)
		client = zlog_register_client_locked(module);
	mutex_unlock(&zlog_registry_lock);
	return client;
}
EXPORT_SYMBOL_GPL(zlog_register_client_protected);

/* Called after the SRCU grace period, with zlog_registry_lock held. */
static void zlog_clear_client_locked(struct zlog_client *client)
{
	int client_id;

	mutex_lock(&client->client_lock);
	client_id = client->client_id;
	kfree(client->dump_buff);
	client->dump_buff = NULL;
	client->read_size = 0;
	client->used_size = 0;
	client->buff_size = ZLOG_RECORD_SIZE;
	memset(client->client_name, 0, sizeof(client->client_name));
	memset(client->device_name, 0, sizeof(client->device_name));
	memset(client->ic_name, 0, sizeof(client->ic_name));
	memset(client->module_name, 0, sizeof(client->module_name));
	client->client_id = 0;
	client->cops = NULL;
	set_bit(ZLOG_FLAG_UNREGISTER, &client->buff_flag);
	mutex_unlock(&client->client_lock);
	pr_info("ZLOG_COMM: %s: client %d unregister success\n", __func__, client_id);
}

void zlog_unregister_client(struct zlog_client *client)
{
	unsigned int i;
	bool detached = false;

	if (!g_zlog_server.init_finished || !client)
		return;
	mutex_lock(&zlog_registry_lock);
	for (i = 0; i < ZLOG_CLIENT_MAX; i++)
		if (client == &g_zlog_server.client_list[i])
			break;
	if (i == ZLOG_CLIENT_MAX)
		goto unlock;
	mutex_lock(&client->client_lock);
	if (client->initialized && !zlog_retiring[i]) {
		zlog_retiring[i] = true;
		client->initialized = false;
		detached = true;
	}
	mutex_unlock(&client->client_lock);
unlock:
	mutex_unlock(&zlog_registry_lock);
	if (!detached)
		return;

	/* Callers must not unregister from within a zlog notify callback. */
	synchronize_srcu(&zlog_callback_srcu);
	mutex_lock(&zlog_registry_lock);
	zlog_clear_client_locked(client);
	zlog_retiring[i] = false;
	mutex_unlock(&zlog_registry_lock);
}
EXPORT_SYMBOL(zlog_unregister_client);

static void zlog_reset_client_locked(struct zlog_client *client)
{
	if (!client->initialized || !client->dump_buff)
		return;
	client->error_no = 0;
	client->read_size = 0;
	client->used_size = 0;
	memset(client->dump_buff, 0, client->buff_size);
	clear_bit(ZLOG_FLAG_REGISTERED, &client->buff_flag);
}

void zlog_reset_client(struct zlog_client *client)
{
	if (!g_zlog_server.init_finished) {
		pr_err("ZLOG_COMM: %s: %s g_zlog_server not init_finished\n",
		       __func__, __func__);
		return;
	}
	if (!client) {
		pr_err("ZLOG_COMM: %s: client is null\n", __func__);
		return;
	}

	mutex_lock(&client->client_lock);
	zlog_reset_client_locked(client);
	mutex_unlock(&client->client_lock);
}
EXPORT_SYMBOL(zlog_reset_client);

static __always_inline char *zlog_create_event(size_t capacity)
{
	return kzalloc(capacity, GFP_KERNEL);
}

static void zlog_handle_work(struct work_struct *work)
{
	struct zlog_client *client;
	char *event_buffer;
	size_t event_capacity;
	size_t content_length;
	size_t remaining;
	unsigned int i;
	int offset;
	int timestamp_length;
	int length;
	int ret;

	pr_info("ZLOG_COMM: %s: %s enter\n", __func__, __func__);
	for (i = 0; i < ZLOG_CLIENT_MAX; i++) {
		client = &g_zlog_server.client_list[i];
		mutex_lock(&client->client_lock);
		if (!client->initialized || !client->dump_buff) {
			mutex_unlock(&client->client_lock);
			continue;
		}
		pr_info("ZLOG_COMM: %s: No.%d client name %s flag 0x%lx\n",
			__func__, i, client->client_name, client->buff_flag);
		ret = test_and_clear_bit(ZLOG_FLAG_NOTIFY, &client->buff_flag);
		if (!ret) {
			mutex_unlock(&client->client_lock);
			continue;
		}
		event_capacity = client->used_size + ZLOG_EVENT_OVERHEAD;
		event_buffer = zlog_create_event(event_capacity);
		if (!event_buffer) {
			pr_err("ZLOG_COMM: %s: kmalloc event_buff failed\n",
			       "zlog_create_event");
			pr_err("ZLOG_COMM: %s: zlog_create_event failed\n",
			       "zlog_report_event");
			zlog_reset_client_locked(client);
			mutex_unlock(&client->client_lock);
			continue;
		}

		struct timespec64 now;
		struct rtc_time tm;
		char timestamp[128];

		ktime_get_real_ts64(&now);
		now.tv_sec -= sys_tz.tz_minuteswest * 60;
		rtc_time64_to_tm(now.tv_sec, &tm);
		timestamp_length = sprintf(timestamp,
			"[%04d-%02d-%02d %02d:%02d:%02d]",
			tm.tm_year + 1900, tm.tm_mon + 1, tm.tm_mday,
			tm.tm_hour, tm.tm_min, tm.tm_sec);

		offset = snprintf(event_buffer, event_capacity, "MOD_NO: %d; ",
				  client->module_no);
		offset += snprintf(event_buffer + offset, event_capacity - offset,
				   "ENO: 0x%x; ",
				   client->error_no | (client->module_no << 24));
		if (timestamp_length > 0) {
			timestamp[timestamp_length] = '\0';
			offset += snprintf(event_buffer + offset, event_capacity - offset,
					   "TIME: %s; ", timestamp);
		}
		offset += snprintf(event_buffer + offset, event_capacity - offset,
				   "CLT_NAME: %s; ", client->client_name);
		offset += snprintf(event_buffer + offset, event_capacity - offset,
				   "DEV_NAME: %s; ", client->device_name);
		offset += snprintf(event_buffer + offset, event_capacity - offset,
				   "MOD_NAME: %s; ", client->module_name);
		offset += snprintf(event_buffer + offset, event_capacity - offset,
				   "IC_NAME: %s; ", client->ic_name);
		length = snprintf(event_buffer + offset, event_capacity - offset,
				  "CONTENT: ");
		offset += length;
		remaining = (size_t)offset <= event_capacity ?
			event_capacity - (size_t)offset : 0;
		if (remaining < client->used_size) {
			pr_err("ZLOG_COMM: record exceeds event buffer\n");
			mutex_unlock(&client->client_lock);
			kfree(event_buffer);
			continue;
		}
		memcpy(event_buffer + offset, client->dump_buff,
		       client->used_size);
		content_length = client->used_size;
		/* Clear this generation before the slot can be retired or reused. */
		zlog_reset_client_locked(client);
		mutex_unlock(&client->client_lock);

		ret = zlog_write_internal(event_buffer, content_length + offset);
		if (ret < 0)
			pr_err("ZLOG_COMM: %s: zlog_write_internal failed\n",
			       "zlog_report_event");
		kfree(event_buffer);

	}
	pr_info("ZLOG_COMM: %s: %s exit\n", __func__, __func__);
}

static ssize_t zlog_comm_read(struct file *file, char __user *buffer,
			      size_t count, loff_t *offset)
{
	return count;
}

static ssize_t zlog_comm_write(struct file *file, const char __user *buffer,
			       size_t count, loff_t *offset)
{
	struct zlog_command command;
	struct zlog_client *client;
	u32 module_no;
	unsigned int i;

	if (count != sizeof(command)) {
		pr_err("ZLOG_COMM: %s: count(%zu) != zlog_cmd_t(%lu)\n",
		       __func__, count, sizeof(command));
		return -EINVAL;
	}
	if (copy_from_user(&command, buffer, count)) {
		pr_err("ZLOG_COMM: %s: copy from user failed\n", __func__);
		return -ENOMEM;
	}
	module_no = command.module_no;

	for (i = 0; i < ZLOG_CLIENT_MAX; i++) {
		int token;
		int (*notify)(void *, int) = NULL;

		client = &g_zlog_server.client_list[i];
		token = srcu_read_lock(&zlog_callback_srcu);
		mutex_lock(&client->client_lock);
		if (client->initialized && client->module_no == module_no && client->cops)
			notify = client->cops->dump_func;
		mutex_unlock(&client->client_lock);
		if (notify)
			notify(client, module_no);
		srcu_read_unlock(&zlog_callback_srcu, token);
	}
	return count;
}

static long zlog_comm_ioctl(struct file *file, unsigned int cmd,
			    unsigned long arg)
{
	return 0;
}

static int zlog_comm_open(struct inode *inode, struct file *file)
{
	atomic_inc(&g_zlog_server.use_count);
	pr_err("ZLOG_COMM: %s: open successed, use_cnt %d",
	       __func__, atomic_read(&g_zlog_server.use_count));
	return 0;
}

static int zlog_comm_release(struct inode *inode, struct file *file)
{
	atomic_dec(&g_zlog_server.use_count);
	pr_err("ZLOG_COMM: %s: close successed, use_cnt %d",
	       __func__, atomic_read(&g_zlog_server.use_count));
	return 0;
}

static const struct file_operations zlog_comm_fops = {
	.owner = THIS_MODULE,
	.read = zlog_comm_read,
	.write = zlog_comm_write,
	.unlocked_ioctl = zlog_comm_ioctl,
	.compat_ioctl = zlog_comm_ioctl,
	.open = zlog_comm_open,
	.release = zlog_comm_release,
};

static noinline int __init zlog_comm_create_ctrl_dev(void)
{
	int ret;

	g_zlog_server.miscdev.minor = MISC_DYNAMIC_MINOR;
	g_zlog_server.miscdev.name = kstrdup("zlog_comm", GFP_KERNEL);
	if (!g_zlog_server.miscdev.name)
		return -ENOMEM;
	g_zlog_server.miscdev.fops = &zlog_comm_fops;
	g_zlog_server.miscdev.parent = NULL;
	ret = misc_register(&g_zlog_server.miscdev);
	if (ret) {
		pr_err("ZLOG_COMM: %s: failed to register misc device for log '%s'!\n",
		       __func__, g_zlog_server.miscdev.name);
		kfree(g_zlog_server.miscdev.name);
		g_zlog_server.miscdev.name = NULL;
	} else {
		pr_info("ZLOG_COMM: %s: created zlog '%s'\n",
			__func__, g_zlog_server.miscdev.name);
	}
	return ret;
}

static int __init zlog_common_init(void)
{
	unsigned int i;
	int ret;

	memset(&g_zlog_server, 0, sizeof(g_zlog_server));
	for (i = 0; i < ZLOG_CLIENT_MAX; i++)
		mutex_init(&g_zlog_server.client_list[i].client_lock);
	g_zlog_server.workqueue = alloc_workqueue("%s", 0x6000a, 1,
						  "zlog_handle_service");
	if (!g_zlog_server.workqueue)
		return -ENOMEM;
	INIT_DELAYED_WORK(&g_zlog_server.report_work, zlog_handle_work);
	ret = zlog_comm_create_ctrl_dev();
	if (ret) {
		destroy_workqueue(g_zlog_server.workqueue);
		g_zlog_server.workqueue = NULL;
		return ret;
	}
	atomic_set(&g_zlog_server.use_count, 0);
	g_zlog_server.init_flags = 1;
	pr_info("ZLOG_COMM: %s: %s called\n", __func__, __func__);
	return 0;
}
module_init(zlog_common_init);

MODULE_LICENSE("GPL v2");
MODULE_DESCRIPTION("zlog common");
MODULE_AUTHOR("zte.com.cn");

MODULE_VERSION("coding-br-zlog-protected-1");
