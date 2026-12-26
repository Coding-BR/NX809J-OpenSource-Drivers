// SPDX-License-Identifier: GPL-2.0-only
#include <linux/delay.h>
#include <linux/errno.h>
#include <linux/init.h>
#include <linux/kprobes.h>
#include <linux/module.h>
#include <linux/string.h>
#include "zlog_common.h"

#define TEST_MODULE_NO 0x7ffffffe
#define TEST_NOTIFY_BIT 3
#define WAIT_STEPS 500

static const char prefix[] = "MOD_NO: 2147483646; ";
static const char marker[] = "coding-br-notify-6f3a9e";
static atomic_t write_result = ATOMIC_INIT(0);

struct observed_write {
	unsigned long count;
};

/* Inspect only the fixed test prefix and marker. Never save other log data. */
static int notify_entry(struct kretprobe_instance *instance, struct pt_regs *regs)
{
	struct observed_write *data = (void *)instance->data;
	const char *buf = (const char *)regs_get_kernel_argument(regs, 0);
	unsigned long count = regs_get_kernel_argument(regs, 1);

	if (!buf || count < sizeof(prefix) - 1 || count > 4096 ||
	    memcmp(buf, prefix, sizeof(prefix) - 1) ||
	    !strnstr(buf, marker, count))
		return 1;
	data->count = count;
	return 0;
}

static int notify_return(struct kretprobe_instance *instance, struct pt_regs *regs)
{
	struct observed_write *data = (void *)instance->data;
	long ret = (long)regs_return_value(regs);

	atomic_set(&write_result, ret == data->count ? 1 : -1);
	return 0;
}

static struct kretprobe write_probe = {
	.kp.symbol_name = "zlog_write_internal",
	.entry_handler = notify_entry,
	.handler = notify_return,
	.data_size = sizeof(struct observed_write),
	.maxactive = 32,
};

static int __init coding_br_zlog_notify_init(void)
{
	struct zlog_mod_info info = {
		.module_no = TEST_MODULE_NO,
		.client_name = "coding-br-notify",
		.device_name = "test",
		.ic_name = "test",
		.module_name = "coding-br",
	};
	struct zlog_client *client;
	bool finished = false, safe_to_unregister = false;
	int i, ret;

	ret = register_kretprobe(&write_probe);
	if (ret) {
		pr_err("Coding-BR zlog notify: probe unavailable %d\n", ret);
		return ret;
	}
	client = zlog_register_client(&info);
	if (!client) {
		ret = -ENOMEM;
		goto out_probe;
	}
	ret = zlog_client_record(client, "%s", marker);
	if (ret != sizeof(marker) - 1) {
		ret = -EIO;
		goto out_client;
	}

	zlog_client_notify(client, 0x42);
	for (i = 0; i < WAIT_STEPS; i++) {
		mutex_lock(&client->client_lock);
		finished = !client->record_length &&
			   !test_bit(TEST_NOTIFY_BIT, &client->flags);
		mutex_unlock(&client->client_lock);
		if (finished)
			break;
		msleep(20);
	}
	if (!finished) {
		/* Cancel only our own pending flag if the worker has not taken it. */
		mutex_lock(&client->client_lock);
		if (test_bit(TEST_NOTIFY_BIT, &client->flags)) {
			clear_bit(TEST_NOTIFY_BIT, &client->flags);
			safe_to_unregister = true;
		} else if (!client->record_length) {
			safe_to_unregister = true;
		}
		mutex_unlock(&client->client_lock);
		if (!safe_to_unregister) {
			/* The worker may still hold this slot. Do not recycle it. */
			pr_err("Coding-BR zlog notify: timeout, client retained until reboot\n");
			ret = -ETIMEDOUT;
			goto out_probe;
		}
	}
	ret = finished && atomic_read(&write_result) == 1 ? 0 : -EIO;
out_client:
	zlog_unregister_client(client);
out_probe:
	unregister_kretprobe(&write_probe);
	if (ret)
		pr_err("Coding-BR zlog notify: FAIL %d\n", ret);
	else
		pr_info("Coding-BR zlog notify: PASS event written and client reset\n");
	return ret;
}

static void __exit coding_br_zlog_notify_exit(void)
{
}

module_init(coding_br_zlog_notify_init);
module_exit(coding_br_zlog_notify_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Coding-BR private zlog notification test");
MODULE_AUTHOR("Coding-BR");
