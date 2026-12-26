// SPDX-License-Identifier: GPL-2.0-only
/* Runs only in the isolated QEMU kernel described in the test documentation. */
#include <linux/module.h>
#include <linux/completion.h>
#include <linux/kthread.h>
#include <linux/jiffies.h>
#include <linux/kernel.h>
#include <linux/err.h>
#include <linux/sched/task.h>
#include <linux/delay.h>
#include "../../../variants/protected/zte_misc/zte_misc_owned.h"

static DECLARE_COMPLETION(entered);
static DECLARE_COMPLETION(release_reader);
static DECLARE_COMPLETION(reader_done);
static DECLARE_COMPLETION(unregister_started);
static DECLARE_COMPLETION(unregister_done);
static int reader_result, unregister_result;
static int test_token;

static int test_get(char *buf, const void *arg)
{
	if (arg) {
		complete(&entered);
		wait_for_completion(&release_reader);
	}
	return scnprintf(buf, 64, "42\n");
}

static const struct zte_misc_ops test_ops = {
	.node_name = "zlog_enable_test",
	.get = test_get,
};

static int reader_thread(void *unused)
{
	reader_result = zte_misc_get_node_val(test_ops.node_name);
	complete(&reader_done);
	return 0;
}

static int unregister_thread(void *unused)
{
	complete(&unregister_started);
	unregister_result = zte_misc_unregister_owned(&test_ops, &test_token, THIS_MODULE);
	complete(&unregister_done);
	return 0;
}

static int __init lifecycle_test_init(void)
{
	struct task_struct *reader = NULL, *remover = NULL;
	unsigned long deadline;
	int ret, cleanup;

	ret = zte_misc_register_owned(&test_ops, &test_token, THIS_MODULE);
	if (ret)
		return ret;
	if (zte_misc_register_owned(&test_ops, &test_token, THIS_MODULE) != -EFAULT ||
	    zte_misc_unregister_owned(&test_ops, NULL, NULL) != -EPERM) {
		ret = -EINVAL;
		goto out;
	}
	reader = kthread_create(reader_thread, NULL, "zte-test-reader");
	if (IS_ERR(reader)) {
		ret = PTR_ERR(reader);
		reader = NULL;
		goto out;
	}
	get_task_struct(reader);
	wake_up_process(reader);
	if (!wait_for_completion_timeout(&entered, 5 * HZ)) {
		ret = -ETIMEDOUT;
		goto out;
	}
	remover = kthread_create(unregister_thread, NULL, "zte-test-remove");
	if (IS_ERR(remover)) {
		ret = PTR_ERR(remover);
		remover = NULL;
		goto out;
	}
	get_task_struct(remover);
	wake_up_process(remover);
	if (!wait_for_completion_timeout(&unregister_started, 5 * HZ)) {
		ret = -ETIMEDOUT;
		goto out;
	}
	/* Verify removal has actually detached the binding before releasing it. */
	deadline = jiffies + 5 * HZ;
	do {
		ret = zte_misc_register_owned(&test_ops, &test_token, THIS_MODULE);
		if (ret == -EBUSY)
			break;
		if (ret != -EFAULT) {
			ret = -EINVAL;
			goto out;
		}
		msleep(1);
	} while (time_before(jiffies, deadline));
	if (ret != -EBUSY) {
		ret = -ETIMEDOUT;
		goto out;
	}
	if (wait_for_completion_timeout(&unregister_done, msecs_to_jiffies(100))) {
		ret = -EINVAL;
		goto out;
	}
	ret = 0;
out:
	complete_all(&release_reader);
	if (reader) {
		kthread_stop(reader);
		put_task_struct(reader);
	}
	if (remover) {
		kthread_stop(remover);
		put_task_struct(remover);
		if (unregister_result)
			ret = unregister_result;
	}
	cleanup = zte_misc_unregister_owned(&test_ops, &test_token, THIS_MODULE);
	if (cleanup && cleanup != -ENOENT)
		ret = cleanup;
	if (!ret && (reader_result != 42 ||
		     zte_misc_get_node_val(test_ops.node_name) != -EINVAL))
		ret = -EINVAL;
	pr_info("zte-lifecycle-test: %s (%d)\n", ret ? "FAIL" : "PASS", ret);
	return ret;
}

static void __exit lifecycle_test_exit(void) { }
module_init(lifecycle_test_init);
module_exit(lifecycle_test_exit);
MODULE_LICENSE("GPL");
