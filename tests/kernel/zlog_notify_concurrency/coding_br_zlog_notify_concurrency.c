// SPDX-License-Identifier: GPL-2.0-only
#include <linux/completion.h>
#include <linux/delay.h>
#include <linux/errno.h>
#include <linux/init.h>
#include <linux/kprobes.h>
#include <linux/kthread.h>
#include <linux/module.h>
#include <linux/string.h>
#include "zlog_common.h"

#define CLIENTS 4
#define THREADS 8
#define NOTIFIES 100
#define NOTIFY_BIT 3
#define WAIT_STEPS 500

static const char * const names[CLIENTS] = {
	"coding-br-ns0", "coding-br-ns1", "coding-br-ns2", "coding-br-ns3",
};
static const char * const prefixes[CLIENTS] = {
	"MOD_NO: 2147482624; ", "MOD_NO: 2147482625; ",
	"MOD_NO: 2147482626; ", "MOD_NO: 2147482627; ",
};
static struct zlog_client *clients[CLIENTS];
static atomic_t writes[CLIENTS];
static atomic_t write_errors = ATOMIC_INIT(0);
static atomic_t active_work = ATOMIC_INIT(0);
static atomic_t finished_work = ATOMIC_INIT(0);
static DECLARE_COMPLETION(start);

struct write_args {
	unsigned long count;
	int index;
};

static int write_entry(struct kretprobe_instance *instance, struct pt_regs *regs)
{
	struct write_args *data = (void *)instance->data;
	const char *buf = (const char *)regs_get_kernel_argument(regs, 0);
	unsigned long count = regs_get_kernel_argument(regs, 1);
	int i;

	if (!buf || count < strlen(prefixes[0]) || count > 4096)
		return 1;
	for (i = 0; i < CLIENTS; i++) {
		size_t len = strlen(prefixes[i]);

		if (count >= len && !memcmp(buf, prefixes[i], len) &&
		    strnstr(buf, names[i], min_t(unsigned long, count, 256))) {
			data->index = i;
			data->count = count;
			return 0;
		}
	}
	return 1;
}

static int write_return(struct kretprobe_instance *instance, struct pt_regs *regs)
{
	struct write_args *data = (void *)instance->data;
	long ret = (long)regs_return_value(regs);

	if (ret > 0 && (unsigned long)ret == data->count)
		atomic_inc(&writes[data->index]);
	else
		atomic_inc(&write_errors);
	return 0;
}

static int work_entry(struct kretprobe_instance *instance, struct pt_regs *regs)
{
	atomic_inc(&active_work);
	return 0;
}

static int work_return(struct kretprobe_instance *instance, struct pt_regs *regs)
{
	atomic_inc(&finished_work);
	atomic_dec(&active_work);
	return 0;
}

static struct kretprobe writer = {
	.kp.symbol_name = "zlog_exception:zlog_write_internal",
	.entry_handler = write_entry, .handler = write_return,
	.data_size = sizeof(struct write_args), .maxactive = 32,
};
static struct kretprobe worker = {
	.kp.symbol_name = "zlog_common:zlog_handle_work",
	.entry_handler = work_entry, .handler = work_return, .maxactive = 32,
};

struct thread_state {
	struct task_struct *task;
	struct completion done;
	int index, sent;
};
static struct thread_state threads[THREADS];

static int notify_thread(void *arg)
{
	struct thread_state *t = arg;
	int i;

	wait_for_completion(&start);
	for (i = 0; i < NOTIFIES && !kthread_should_stop(); i++) {
		zlog_client_notify(clients[t->index % CLIENTS], 0x44);
		t->sent++;
		usleep_range(1000, 2000);
	}
	complete(&t->done);
	while (!kthread_should_stop())
		msleep(20);
	return 0;
}

static bool drained(void)
{
	int i;
	bool ok = !atomic_read(&active_work);

	for (i = 0; i < CLIENTS; i++) {
		mutex_lock(&clients[i]->client_lock);
		if (clients[i]->record_length ||
		    test_bit(NOTIFY_BIT, &clients[i]->flags) ||
		    !atomic_read(&writes[i]))
			ok = false;
		mutex_unlock(&clients[i]->client_lock);
	}
	return ok && !atomic_read(&active_work) && atomic_read(&finished_work);
}

static int __init coding_br_zlog_notify_concurrency_init(void)
{
	int i, registered = 0, created = 0, sent = 0, observed = 0;
	int ret, work_registered = 0, write_registered = 0;
	bool released = false, notified = false;

	ret = register_kretprobe(&worker);
	if (ret)
		goto out;
	work_registered = 1;
	ret = register_kretprobe(&writer);
	if (ret)
		goto out;
	write_registered = 1;

	for (i = 0; i < CLIENTS; i++) {
		struct zlog_mod_info info = {
			.module_no = 0x7ffffc00 + i, .client_name = names[i],
			.device_name = "test", .ic_name = "test", .module_name = "coding-br",
		};
		clients[i] = zlog_register_client(&info);
		if (!clients[i]) {
			ret = -ENOMEM;
			goto out;
		}
		registered++;
		if (zlog_client_record(clients[i], "%s", "coding-br-notify-stress") !=
		    sizeof("coding-br-notify-stress") - 1) {
			ret = -EIO;
			goto out;
		}
	}
	for (i = 0; i < THREADS; i++) {
		threads[i].index = i;
		init_completion(&threads[i].done);
		threads[i].task = kthread_run(notify_thread, &threads[i], "cb_zlog_n%d", i);
		if (IS_ERR(threads[i].task)) {
			ret = PTR_ERR(threads[i].task);
			threads[i].task = NULL;
			goto out;
		}
		created++;
	}
	notified = true;
	complete_all(&start);
	ret = 0;
	for (i = 0; i < created; i++) {
		if (!wait_for_completion_timeout(&threads[i].done, msecs_to_jiffies(15000))) {
			ret = -ETIMEDOUT;
			break;
		}
	}
out:
	complete_all(&start);
	for (i = 0; i < created; i++) {
		kthread_stop(threads[i].task);
		sent += threads[i].sent;
	}
	if (created && sent)
		notified = true;
	if (notified) {
		for (i = 0; i < WAIT_STEPS && !drained(); i++)
			msleep(20);
		if (!drained() || atomic_read(&write_errors) ||
		    writer.nmissed || worker.nmissed)
			ret = ret ?: -EIO;
		/* Keep slots if a worker may still own them. */
		released = drained();
	} else {
		released = true;
	}
	for (i = 0; i < registered; i++)
		observed += atomic_read(&writes[i]);
	if (released) {
		for (i = 0; i < registered; i++)
			zlog_unregister_client(clients[i]);
	} else {
		pr_err("Coding-BR zlog notify concurrency: clients retained until reboot\n");
		ret = ret ?: -ETIMEDOUT;
	}
	if (write_registered)
		unregister_kretprobe(&writer);
	if (work_registered)
		unregister_kretprobe(&worker);
	pr_info("Coding-BR zlog notify concurrency: %s threads=%d calls=%d writes=%d errors=%d\n",
		ret ? "FAIL" : "PASS", created, sent, observed, atomic_read(&write_errors));
	return ret;
}

static void __exit coding_br_zlog_notify_concurrency_exit(void) {}
module_init(coding_br_zlog_notify_concurrency_init);
module_exit(coding_br_zlog_notify_concurrency_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Coding-BR bounded concurrent zlog notification test");
MODULE_AUTHOR("Coding-BR");
