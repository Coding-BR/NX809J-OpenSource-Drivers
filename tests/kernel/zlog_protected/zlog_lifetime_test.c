// SPDX-License-Identifier: GPL-2.0-only
/* Run only in the isolated QEMU kernel. */
#include <linux/module.h>
#include <linux/completion.h>
#include <linux/workqueue.h>
#include "../../../variants/protected/zlog_common/zlog_common_protected.h"

static bool entered, finished;
static DECLARE_COMPLETION(release_callback);
static DECLARE_COMPLETION(callback_done);

static void release_workfn(struct work_struct *work)
{
	complete_all(&release_callback);
}
static DECLARE_DELAYED_WORK(release_work, release_workfn);
module_param(entered, bool, 0444);
static struct zlog_client *slow_client, *collision_client;

static int slow_notify(void *client, int type)
{
	WRITE_ONCE(entered, true);
	wait_for_completion(&release_callback);
	WRITE_ONCE(finished, true);
	complete(&callback_done);
	return 0;
}

static struct zlog_client_ops slow_ops = { .dump_func = slow_notify };
static struct zlog_mod_info slow_info = {
	.module_no = 0x7654, .name = "qemu_slow", .fops = &slow_ops,
};
static struct zlog_mod_info collision = {
	.module_no = 1, .name = "test_dev_3", .device_name = "FG",
	.ic_name = "bq27z561", .module_name = "cosmx",
};
static struct zlog_mod_info legacy = {
	.module_no = 0x7655, .name = "qemu_legacy",
};

static int __init lifetime_init(void)
{
	struct zlog_client *legacy_client;

	legacy_client = zlog_register_client(&legacy);
	if (!legacy_client)
		return -ENOMEM;
	if (zlog_register_client(&legacy) != legacy_client ||
	    zlog_register_client_protected(&legacy)) {
		zlog_unregister_client(legacy_client);
		return -EINVAL;
	}
	zlog_unregister_client(legacy_client);
	slow_client = zlog_register_client_protected(&slow_info);
	if (!slow_client)
		return -ENOMEM;
	if (zlog_register_client_protected(&slow_info)) {
		zlog_unregister_client(slow_client);
		return -EINVAL;
	}
	collision_client = zlog_register_client_protected(&collision);
	if (!collision_client) {
		zlog_unregister_client(slow_client);
		return -ENOMEM;
	}
	return 0;
}

static void __exit lifetime_exit(void)
{
	/* Release the blocked reader independently of unregister. */
	schedule_delayed_work(&release_work, msecs_to_jiffies(100));
	zlog_unregister_client(slow_client);
	if (!READ_ONCE(finished)) {
		pr_err("ZLOG-QEMU: CALLBACK_NOT_DRAINED\n");
		complete_all(&release_callback);
		wait_for_completion(&callback_done);
	}
	cancel_delayed_work_sync(&release_work);
	zlog_unregister_client(collision_client);
	if (READ_ONCE(entered) && READ_ONCE(finished))
		pr_info("ZLOG-QEMU: CALLBACK_DRAINED\n");
	else
		pr_err("ZLOG-QEMU: CALLBACK_NOT_DRAINED\n");
}
module_init(lifetime_init);
module_exit(lifetime_exit);
MODULE_LICENSE("GPL");
