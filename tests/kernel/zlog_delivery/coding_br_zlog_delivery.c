// SPDX-License-Identifier: GPL-2.0-only
#include <linux/delay.h>
#include <linux/errno.h>
#include <linux/init.h>
#include <linux/kprobes.h>
#include <linux/module.h>
#include <linux/string.h>
#include <linux/uaccess.h>
#include "zlog_common.h"

#define TEST_NOTIFY_BIT 3
#define MAX_READ 256
#define WAIT_STEPS 250
static const char prefix[] = "MOD_NO: 2147483645; ";
static const char marker[] = "coding-br-delivery-8d1e";
static atomic_t seen = ATOMIC_INIT(0);

struct read_args {
	const void __user *buf;
};

/* Nofault access, used only to match the test prefix in a completed read. */
static bool read_user_bytes(void *dst, const void __user *src, size_t size)
{
	unsigned long left;

	if (!access_ok(src, size))
		return false;
	pagefault_disable();
	left = __copy_from_user_inatomic(dst, src, size);
	pagefault_enable();
	return !left;
}

static int read_entry(struct kretprobe_instance *instance, struct pt_regs *regs)
{
	struct read_args *args = (void *)instance->data;

	args->buf = (const void __user *)regs_get_kernel_argument(regs, 1);
	return 0;
}

static int read_return(struct kretprobe_instance *instance, struct pt_regs *regs)
{
	struct read_args *args = (void *)instance->data;
	long length = (long)regs_return_value(regs);
	char head[sizeof(prefix) - 1];
	char sample[MAX_READ + 1];
	size_t n;

	if (length <= 0 || (unsigned long)length < sizeof(prefix) - 1 ||
	    !read_user_bytes(head, args->buf, sizeof(head)) ||
	    memcmp(head, prefix, sizeof(head)))
		return 0;
	n = min_t(size_t, length, MAX_READ);
	if (read_user_bytes(sample, args->buf, n)) {
		sample[n] = '\0';
		if (strnstr(sample, marker, n))
			atomic_set(&seen, 1);
	}
	return 0;
}

static struct kretprobe reader_probe = {
	.kp.symbol_name = "zlog_exception:zlog_read",
	.entry_handler = read_entry,
	.handler = read_return,
	.data_size = sizeof(struct read_args),
	.maxactive = 64,
};

static int __init coding_br_zlog_delivery_init(void)
{
	struct zlog_mod_info info = {
		.module_no = 0x7ffffffd, .client_name = "coding-br-delivery",
		.device_name = "test", .ic_name = "test", .module_name = "coding-br",
	};
	struct zlog_client *client;
	bool finished, safe = false;
	int attempt, i, ret;

	ret = register_kretprobe(&reader_probe);
	if (ret) {
		pr_err("Coding-BR zlog delivery: probe unavailable %d\n", ret);
		return ret;
	}
	client = zlog_register_client(&info);
	if (!client) {
		ret = -ENOMEM;
		goto out_probe;
	}

	/* A reader may already be blocked before the probe is installed.
	 * Allow a second event after the first has completed and the reader
	 * can enter a new read. Never open or consume the shared device.
	 */
	for (attempt = 0; attempt < 2 && !atomic_read(&seen); attempt++) {
		ret = zlog_client_record(client, "%s", marker);
		if (ret != sizeof(marker) - 1) {
			ret = -EIO;
			goto out_client;
		}
		zlog_client_notify(client, 0x43);
		finished = false;
		for (i = 0; i < WAIT_STEPS; i++) {
			mutex_lock(&client->client_lock);
			finished = !client->record_length &&
				   !test_bit(TEST_NOTIFY_BIT, &client->flags);
			mutex_unlock(&client->client_lock);
			if (finished && atomic_read(&seen))
				break;
			/* Allow the existing reader to start its next read. */
			if (finished && !atomic_read(&seen) && i > 100)
				break;
			msleep(20);
		}
		if (!finished) {
			mutex_lock(&client->client_lock);
			if (test_bit(TEST_NOTIFY_BIT, &client->flags)) {
				clear_bit(TEST_NOTIFY_BIT, &client->flags);
				safe = true;
			} else if (!client->record_length) {
				safe = true;
			}
			mutex_unlock(&client->client_lock);
			if (!safe) {
				pr_err("Coding-BR zlog delivery: timeout, client retained until reboot\n");
				ret = -ETIMEDOUT;
				goto out_probe;
			}
			ret = -ETIMEDOUT;
			goto out_client;
		}
	}
	ret = atomic_read(&seen) ? 0 : -ETIMEDOUT;
out_client:
	zlog_unregister_client(client);
out_probe:
	unregister_kretprobe(&reader_probe);
	if (!ret)
		pr_info("Coding-BR zlog delivery: PASS existing reader received test event\n");
	else
		pr_err("Coding-BR zlog delivery: not observed or failed %d\n", ret);
	return ret;
}

static void __exit coding_br_zlog_delivery_exit(void) {}
module_init(coding_br_zlog_delivery_init);
module_exit(coding_br_zlog_delivery_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Coding-BR zlog existing-reader delivery test");
MODULE_AUTHOR("Coding-BR");
