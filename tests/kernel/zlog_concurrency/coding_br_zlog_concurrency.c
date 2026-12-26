// SPDX-License-Identifier: GPL-2.0-only
#include <linux/completion.h>
#include <linux/delay.h>
#include <linux/errno.h>
#include <linux/init.h>
#include <linux/kthread.h>
#include <linux/ktime.h>
#include <linux/module.h>
#include "zlog_common.h"

#define THREADS 8
#define CYCLES 2000

struct worker {
	struct task_struct *task;
	struct completion done;
	struct zlog_client *client;
	unsigned int completed;
	int error;
};

static struct worker workers[THREADS];
static DECLARE_COMPLETION(start);
static struct zlog_client *shared;
static struct zlog_mod_info shared_info = {
	.module_no = 0x7ffffd00, .client_name = "coding-br-shared",
	.device_name = "test", .ic_name = "test", .module_name = "coding-br",
};
static const char * const names[THREADS] = {
	"coding-br-c0", "coding-br-c1", "coding-br-c2", "coding-br-c3",
	"coding-br-c4", "coding-br-c5", "coding-br-c6", "coding-br-c7",
};

static int run_worker(void *arg)
{
	struct worker *w = arg;
	int i;

	wait_for_completion(&start);
	if (zlog_register_client(&shared_info) != shared)
		w->error = -EIO;
	for (i = 0; !w->error && i < CYCLES && !kthread_should_stop(); i++) {
		if (zlog_client_record(w->client, "%s", "x") != 1 ||
		    zlog_client_record(shared, "%s", "y") != 1) {
			w->error = -EIO;
			break;
		}
		zlog_reset_client(w->client);
		zlog_reset_client(shared);
		w->completed++;
		if (!(i & 63))
			cond_resched();
	}
	complete(&w->done);
	/* Remain alive until kthread_stop() joins this task. */
	while (!kthread_should_stop())
		msleep(20);
	return 0;
}

static int __init coding_br_zlog_concurrency_init(void)
{
	int i, created = 0, registered = 0, ret = 0;
	u64 begin, elapsed;
	unsigned int cycles = 0;

	shared = zlog_register_client(&shared_info);
	if (!shared)
		return -ENOMEM;
	for (i = 0; i < THREADS; i++) {
		struct zlog_mod_info info = {
			.module_no = 0x7ffffd01 + i, .client_name = names[i],
			.device_name = "test", .ic_name = "test", .module_name = "coding-br",
		};
		workers[i].client = zlog_register_client(&info);
		if (!workers[i].client) {
			ret = -ENOMEM;
			goto cleanup;
		}
		registered++;
		init_completion(&workers[i].done);
	}
	for (i = 0; i < THREADS; i++) {
		workers[i].task = kthread_run(run_worker, &workers[i], "cb_zlog_%d", i);
		if (IS_ERR(workers[i].task)) {
			ret = PTR_ERR(workers[i].task);
			workers[i].task = NULL;
			goto cleanup;
		}
		created++;
	}
	begin = ktime_get_ns();
	complete_all(&start);
	for (i = 0; i < created; i++) {
		if (!wait_for_completion_timeout(&workers[i].done, msecs_to_jiffies(15000))) {
			ret = -ETIMEDOUT;
			break;
		}
	}
	elapsed = ktime_get_ns() - begin;
	for (i = 0; i < created; i++) {
		kthread_stop(workers[i].task);
		workers[i].task = NULL;
	}
	for (i = 0; i < THREADS; i++) {
		cycles += workers[i].completed;
		if (workers[i].error || workers[i].completed != CYCLES)
			ret = ret ?: -EIO;
	}
	pr_info("Coding-BR zlog concurrency: %s threads=%d cycles=%u elapsed_ns=%llu\n",
		ret ? "FAIL" : "PASS", created, cycles, elapsed);
cleanup:
	complete_all(&start);
	for (i = 0; i < created; i++)
		if (workers[i].task)
			kthread_stop(workers[i].task);
	for (i = 0; i < registered; i++)
		zlog_unregister_client(workers[i].client);
	zlog_unregister_client(shared);
	return ret;
}

static void __exit coding_br_zlog_concurrency_exit(void) {}
module_init(coding_br_zlog_concurrency_init);
module_exit(coding_br_zlog_concurrency_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Coding-BR private zlog concurrency test");
MODULE_AUTHOR("Coding-BR");
