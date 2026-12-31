// SPDX-License-Identifier: GPL-2.0-only
/*
 * Offline reconstruction of the NX809J zlog_test module.
 * The stock implementation leaves workqueue lifetime management incomplete.
 * This candidate is for offline review only.
 */
#include <linux/init.h>
#include <linux/module.h>
#include <linux/random.h>
#include <linux/kernel.h>
#include <linux/workqueue.h>
#include <linux/jiffies.h>
#include "../zlog_common/zlog_common.h"
#include "../zte_misc/zte_misc.h"

#define ZTEST_LOG(fmt, ...) printk(KERN_INFO "ZLOG_TEST: %s: " fmt, __func__, ##__VA_ARGS__)
#define ZTEST_ERR(fmt, ...) printk(KERN_ERR "ZLOG_TEST: %s: " fmt, __func__, ##__VA_ARGS__)

static unsigned int zlog_enable_test_flag;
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
static const struct zlog_client_ops test_ops = {
	.reserved_00 = (void *)poll,
	.notify = dump,
};

static struct zlog_mod_info test_devs[5] = {
	{ .module_no = 1, .client_name = "test_dev_1", .device_name = "TP",
	  .ic_name = "Synopsys", .module_name = "Syn2322", .ops = &test_ops },
	{ .module_no = 1, .client_name = "test_dev_2", .device_name = "CHGING",
	  .ic_name = "mt6360", .module_name = "mtk", .ops = &test_ops },
	{ .module_no = 1, .client_name = "test_dev_3", .device_name = "FG",
	  .ic_name = "bq27z561", .module_name = "cosmx", .ops = &test_ops },
	{ .module_no = 1, .client_name = "test_dev_4", .device_name = "CP",
	  .ic_name = "bq25970", .module_name = "TI", .ops = &test_ops },
	{ .module_no = 1, .client_name = "test_dev_5", .device_name = "CHG_DET",
	  .ic_name = "wt6670", .module_name = "wt", .ops = &test_ops },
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
	u32 n = get_random_u32();
	int j;

	for (j = 0; j < 5; j++)
		zlog_client_record(clients[index], records[index][j]);
	zlog_client_notify(clients[index], 5);
	ZTEST_LOG("%s zlog_client_notify\n", name);
	queue_delayed_work_on(0x20, queues[index], &works[index],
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

static int zlog_enable_test_set(const char *value, const void *arg)
{
	int requested = 0;
	int i;

	if (sscanf(value, "%d", &requested) != 1) {
		ZTEST_LOG("para is invalid\n");
		return -EINVAL;
	}
	ZTEST_LOG("zlog_enable_test_set %d\n", !!requested);
	if (zlog_enable_test_flag == !!requested) {
		ZTEST_LOG("zlog_enable_test_flag alreay is %d\n", !!requested);
		return 0;
	}
	zlog_enable_test_flag = !!requested;
	if (!requested) {
		for (i = 0; i < 5; i++) {
			flush_delayed_work(&works[i]);
			cancel_delayed_work_sync(&works[i]);
		}
		for (i = 0; i < 5; i++)
			zlog_unregister_client(clients[i]);
		for (i = 0; i < 5; i++)
			clients[i] = NULL;
	} else {
		for (i = 0; i < 5; i++) {
			clients[i] = zlog_register_client(&test_devs[i]);
			if (!clients[i])
				ZTEST_ERR("dsm%d reg failed\n", i + 1);
		}
		for (i = 0; i < 5; i++)
			queue_delayed_work_on(0x20, queues[i], &works[i], 0);
	}
	return 0;
}

static int zlog_enable_test_get(char *buffer, const void *arg)
{
	return snprintf(buffer, 0x1000, "%d", zlog_enable_test_flag);
}

struct zte_misc_ops zlog_enable_test_node = {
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
	ret = zte_misc_register_callback(&zlog_enable_test_node, NULL);
	if (ret < 0) {
		ZTEST_LOG("%s zlog_enable_test_node register error ret :%d\n", __func__, ret);
		goto destroy_queues;
	}
	ZTEST_LOG("%s end\n", __func__);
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
	printk(KERN_INFO "ZLOG_TEST: %s: driver remove finished\n", "zlog_test_exit");
}

module_init(zlog_test_init);
module_exit(zlog_test_exit);
MODULE_INFO(built_with, "DDK");
MODULE_LICENSE("GPL v2");
MODULE_DESCRIPTION("zlog test");
MODULE_AUTHOR("zte.com.cn");
