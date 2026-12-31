// SPDX-License-Identifier: GPL-2.0-only
/*
 * Reconstruction of the NX809J zlog_test module.
 * The stock implementation leaves workqueue lifetime management incomplete.
 * This protected variant cancels work and releases its callbacks on exit.
 */
#include <linux/init.h>
#include <linux/module.h>
#include <linux/random.h>
#include <linux/kernel.h>
#include <linux/workqueue.h>
#include <linux/jiffies.h>
#include <linux/mutex.h>
#include "../zlog_common/zlog_common_protected.h"
#include "../zte_misc/zte_misc_owned.h"

#define ZTEST_LOG(fmt, ...) printk(KERN_INFO "ZLOG_TEST: %s: " fmt, __func__, ##__VA_ARGS__)
#define ZTEST_ERR(fmt, ...) printk(KERN_ERR "ZLOG_TEST: %s: " fmt, __func__, ##__VA_ARGS__)

static unsigned int zlog_enable_test_flag;
static DEFINE_MUTEX(zlog_test_lock);
static struct zlog_client *clients[5];
static struct workqueue_struct *queues[5];
static struct delayed_work works[5];

static int poll(void)
{
	u32 n = get_random_u32();
	int result = (n & 1) ? 0 : 5;

	ZTEST_LOG("%s enter random num %u, result %d\n", __func__, n, result);
	return result;
}

static int dump(void *data, int type)
{
	struct zlog_client *client = data;

	ZTEST_LOG("%s called, type %d\n", __func__, type);
	zlog_client_record(client, "dumpdumpdumpdumpdumpdump1\n");
	zlog_client_record(client, "dumpdumpdumpdumpdumpdump2\n");
	zlog_client_record(client, "dumpdumpdumpdumpdumpdump3\n");
	zlog_client_record(client, "dumpdumpdumpdumpdumpdump4\n");
	zlog_client_record(client, "dumpdumpdumpdumpdumpdump5\n");
	zlog_client_notify(client, 0x40010a);
	ZTEST_LOG("%s zlog_client_notify\n", __func__);
	return 0;
}

/* The first slot is called poll in the stock object. */
static struct zlog_client_ops test_ops = {
	.poll_state = poll,
	.dump_func = dump,
};

static struct zlog_mod_info test_devs[5] = {
	{ .module_no = 1, .name = "test_dev_1", .device_name = "TP",
	  .ic_name = "Synopsys", .module_name = "Syn2322", .fops = &test_ops },
	{ .module_no = 1, .name = "test_dev_2", .device_name = "CHGING",
	  .ic_name = "mt6360", .module_name = "mtk", .fops = &test_ops },
	{ .module_no = 1, .name = "test_dev_3", .device_name = "FG",
	  .ic_name = "bq27z561", .module_name = "cosmx", .fops = &test_ops },
	{ .module_no = 1, .name = "test_dev_4", .device_name = "CP",
	  .ic_name = "bq25970", .module_name = "TI", .fops = &test_ops },
	{ .module_no = 1, .name = "test_dev_5", .device_name = "CHG_DET",
	  .ic_name = "wt6670", .module_name = "wt", .fops = &test_ops },
};

static const char * const records[5][5] = {
	{ "111111111111111111111\n", "222222222222222222222\n", "333333333333333333333\n",
	  "444444444444444444444\n", "555555555555555555555\n" },
	{ "1010101010101010101010\n", "2020202020202020202020\n", "3030303030303030303030\n",
	  "4040404040404040404040\n", "5050505050505050505050\n" },
	{ "AAAAAAAAAAAAAAAAAAAAA1\n", "BBBBBBBBBBBBBBBBBBBBB2\n", "CCCCCCCCCCCCCCCCCCCCC3\n",
	  "DDDDDDDDDDDDDDDDDDD4\n", "EEEEEEEEEEEEEEEEEEEEEEE5\n" },
	{ "Kaka is an amazing palyer\n", "Ronaldo is an amazing palyer\n", "Ronney is an amazing palyer\n",
	  "Henny is an amazing palyer\n", "Veri is an amazing palyer\n" },
	{ "National derby:\n", "Real Madrid vs  Barcelona\n", "Manchester United vs Chelsea\n",
	  "AC milan vs Juventus\n", "Bayern Munich vs Hertha BSC\n" },
};

static void run_test(unsigned int index, const char *name)
{
	u32 n;
	int j;

	if (!READ_ONCE(zlog_enable_test_flag))
		return;
	n = get_random_u32();
	for (j = 0; j < 5; j++)
		zlog_client_record(clients[index], records[index][j]);
	zlog_client_notify(clients[index], 5);
	ZTEST_LOG("%s zlog_client_notify\n", name);
	if (READ_ONCE(zlog_enable_test_flag))
		queue_delayed_work(queues[index], &works[index],
				      msecs_to_jiffies((n % 5) * 1000));
}

#define TEST_WORKER(n, index) \
static void zlog_test##n##_thread(struct work_struct *work) \
{ \
	run_test(index, __func__); \
}
TEST_WORKER(1, 0)
TEST_WORKER(2, 1)
TEST_WORKER(3, 2)
TEST_WORKER(4, 3)
TEST_WORKER(5, 4)

/* Called with zlog_test_lock held. Workers never acquire this mutex. */
static void zlog_test_stop(void)
{
	int i;

	WRITE_ONCE(zlog_enable_test_flag, 0);
	for (i = 0; i < 5; i++)
		cancel_delayed_work_sync(&works[i]);
	for (i = 0; i < 5; i++) {
		if (clients[i]) {
			zlog_unregister_client(clients[i]);
			clients[i] = NULL;
		}
	}
}

static int zlog_enable_test_set(const char *value, const void *arg)
{
	int requested = 0, i, ret = 0;

	if (sscanf(value, "%d", &requested) != 1) {
		ZTEST_LOG("para is invalid\n");
		return -EINVAL;
	}
	mutex_lock(&zlog_test_lock);
	if (zlog_enable_test_flag == !!requested)
		goto out;
	if (!requested) {
		zlog_test_stop();
		goto out;
	}
	for (i = 0; i < 5; i++) {
		clients[i] = zlog_register_client_protected(&test_devs[i]);
		if (!clients[i]) {
			ret = -ENOMEM;
			while (i > 0) {
				--i;
				zlog_unregister_client(clients[i]);
				clients[i] = NULL;
			}
			goto out;
		}
	}
	WRITE_ONCE(zlog_enable_test_flag, 1);
	for (i = 0; i < 5; i++)
		queue_delayed_work(queues[i], &works[i], 0);
out:
	mutex_unlock(&zlog_test_lock);
	return ret;
}

static int zlog_enable_test_get(char *buffer, const void *arg)
{
	return snprintf(buffer, 0x1000, "%d", READ_ONCE(zlog_enable_test_flag));
}

static const struct zte_misc_ops zlog_enable_test_node = {
	.node_name = "zlog_enable_test",
	.set = zlog_enable_test_set,
	.get = zlog_enable_test_get,
};

static int __init zlog_test_init(void)
{
	static const char * const names[] = {
		"zlog_test1_workqueue", "zlog_test2_workqueue", "zlog_test3_workqueue",
		"zlog_test4_workqueue", "zlog_test5_workqueue",
	};
	static work_func_t const functions[] = {
		zlog_test1_thread, zlog_test2_thread, zlog_test3_thread,
		zlog_test4_thread, zlog_test5_thread,
	};
	int i, ret;

	for (i = 0; i < 5; i++) {
		queues[i] = alloc_workqueue("%s", 0x6000a, 1, names[i]);
		if (!queues[i]) {
			ret = -ENOMEM;
			goto destroy_queues;
		}
		INIT_DELAYED_WORK(&works[i], functions[i]);
	}
	ret = zte_misc_register_owned(&zlog_enable_test_node, NULL, THIS_MODULE);
	if (ret)
		goto destroy_queues;
	return 0;

destroy_queues:
	while (i > 0) {
		--i;
		destroy_workqueue(queues[i]);
		queues[i] = NULL;
	}
	return ret;
}

static void __exit zlog_test_exit(void)
{
	int i;

	/* Stop new parameter calls and wait for existing calls first. */
	WARN_ON(zte_misc_unregister_owned(&zlog_enable_test_node, NULL, THIS_MODULE));
	mutex_lock(&zlog_test_lock);
	zlog_test_stop();
	mutex_unlock(&zlog_test_lock);
	for (i = 0; i < 5; i++) {
		destroy_workqueue(queues[i]);
		queues[i] = NULL;
	}
}

module_init(zlog_test_init);
module_exit(zlog_test_exit);
MODULE_INFO(built_with, "DDK");
MODULE_LICENSE("GPL v2");
MODULE_DESCRIPTION("zlog test");
MODULE_AUTHOR("zte.com.cn");

MODULE_VERSION("coding-br-zlog-protected-1");
