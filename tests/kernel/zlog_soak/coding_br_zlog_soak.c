// SPDX-License-Identifier: GPL-2.0-only
#include <linux/completion.h>
#include <linux/delay.h>
#include <linux/errno.h>
#include <linux/init.h>
#include <linux/kprobes.h>
#include <linux/kthread.h>
#include <linux/ktime.h>
#include <linux/module.h>
#include <linux/string.h>
#include "zlog_common.h"

#define CLIENTS 4
#define DURATION_NS (60ULL * NSEC_PER_SEC)
#define NOTIFY_NS (5ULL * NSEC_PER_SEC)
#define NOTIFY_BIT 3
#define WAIT_STEPS 500

static const char * const names[CLIENTS] = {
	"coding-br-soak0", "coding-br-soak1", "coding-br-soak2", "coding-br-soak3",
};
static const char * const prefixes[CLIENTS] = {
	"MOD_NO: 2147482368; ", "MOD_NO: 2147482369; ",
	"MOD_NO: 2147482370; ", "MOD_NO: 2147482371; ",
};
static atomic_t writes[CLIENTS];
static atomic_t write_errors = ATOMIC_INIT(0);
static atomic_t active_work = ATOMIC_INIT(0);
static DECLARE_COMPLETION(start);
static u64 end_ns, begin_ns;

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
	struct zlog_client *client;
	u64 cycles, notifications, max_notify_ns;
	int index, error;
	bool pending;
};
static struct thread_state threads[CLIENTS];

static int run_thread(void *arg)
{
	struct thread_state *t = arg;
	u64 next, started, elapsed;
	int i;

	wait_for_completion(&start);
	next = begin_ns + NOTIFY_NS;
	while (!kthread_should_stop() && ktime_get_ns() < end_ns) {
		if (zlog_client_record(t->client, "%s", "coding-br-soak") != 14) {
			t->error = -EIO;
			break;
		}
		if (ktime_get_ns() >= next) {
			int before = atomic_read(&writes[t->index]);
			bool reset = false;

			t->pending = true;
			started = ktime_get_ns();
			zlog_client_notify(t->client, 0x45);
			t->notifications++;
			for (i = 0; i < WAIT_STEPS && !kthread_should_stop(); i++) {
				mutex_lock(&t->client->client_lock);
				reset = !t->client->record_length &&
					!test_bit(NOTIFY_BIT, &t->client->flags);
				mutex_unlock(&t->client->client_lock);
				if (reset)
					break;
				msleep(20);
			}
			if (!reset || atomic_read(&writes[t->index]) != before + 1) {
				t->error = -ETIMEDOUT;
				break;
			}
			t->pending = false;
			elapsed = ktime_get_ns() - started;
			if (elapsed > t->max_notify_ns)
				t->max_notify_ns = elapsed;
			next += NOTIFY_NS;
		} else {
			zlog_reset_client(t->client);
		}
		t->cycles++;
		msleep(10);
	}
	complete(&t->done);
	while (!kthread_should_stop())
		msleep(20);
	return 0;
}

static int __init coding_br_zlog_soak_init(void)
{
	int i, ret, registered = 0, created = 0;
	bool writer_on = false, worker_on = false, safe = true;
	u64 cycles = 0, notifications = 0, max_ns = 0, elapsed;
	int observed = 0;

	ret = register_kretprobe(&worker);
	if (ret)
		goto out;
	worker_on = true;
	ret = register_kretprobe(&writer);
	if (ret)
		goto out;
	writer_on = true;
	for (i = 0; i < CLIENTS; i++) {
		struct zlog_mod_info info = {
			.module_no = 0x7ffffb00 + i, .client_name = names[i],
			.device_name = "test", .ic_name = "test", .module_name = "coding-br",
		};
		threads[i].client = zlog_register_client(&info);
		if (!threads[i].client) {
			ret = -ENOMEM;
			goto out;
		}
		registered++;
		threads[i].index = i;
		init_completion(&threads[i].done);
	}
	for (i = 0; i < CLIENTS; i++) {
		threads[i].task = kthread_run(run_thread, &threads[i], "cb_zlog_soak%d", i);
		if (IS_ERR(threads[i].task)) {
			ret = PTR_ERR(threads[i].task);
			threads[i].task = NULL;
			goto out;
		}
		created++;
	}
	begin_ns = ktime_get_ns();
	end_ns = begin_ns + DURATION_NS;
	complete_all(&start);
	for (i = 0; i < created; i++) {
		if (!wait_for_completion_timeout(&threads[i].done, msecs_to_jiffies(80000))) {
			ret = -ETIMEDOUT;
			break;
		}
	}
	elapsed = ktime_get_ns() - begin_ns;
out:
	/* On setup failure, stop blocked threads without starting the soak. */
	if (!begin_ns)
		for (i = 0; i < created; i++)
			threads[i].error = -ECANCELED;
	complete_all(&start);
	for (i = 0; i < created; i++)
		kthread_stop(threads[i].task);
	for (i = 0; i < registered; i++) {
		cycles += threads[i].cycles;
		notifications += threads[i].notifications;
		observed += atomic_read(&writes[i]);
		if (threads[i].max_notify_ns > max_ns)
			max_ns = threads[i].max_notify_ns;
		if (threads[i].error || threads[i].pending ||
		    atomic_read(&writes[i]) != threads[i].notifications)
			ret = ret ?: -EIO;
	}
	for (i = 0; i < WAIT_STEPS && atomic_read(&active_work); i++)
		msleep(20);
	if (atomic_read(&active_work))
		safe = false;
	for (i = 0; i < registered; i++)
		if (threads[i].pending)
			safe = false;
	if (safe) {
		for (i = 0; i < registered; i++)
			zlog_unregister_client(threads[i].client);
	} else {
		pr_err("Coding-BR zlog soak: clients retained until reboot\n");
		ret = ret ?: -ETIMEDOUT;
	}
	if (writer_on && worker_on && (writer.nmissed || worker.nmissed ||
	    atomic_read(&write_errors)))
		ret = ret ?: -EIO;
	if (writer_on)
		unregister_kretprobe(&writer);
	if (worker_on)
		unregister_kretprobe(&worker);
	elapsed = begin_ns ? ktime_get_ns() - begin_ns : 0;
	pr_info("Coding-BR zlog soak: %s threads=%d cycles=%llu notifications=%llu writes=%d errors=%d elapsed_ns=%llu max_notify_ns=%llu\n",
		ret ? "FAIL" : "PASS", created, cycles, notifications, observed,
		atomic_read(&write_errors), elapsed, max_ns);
	return ret;
}

static void __exit coding_br_zlog_soak_exit(void) {}
module_init(coding_br_zlog_soak_init);
module_exit(coding_br_zlog_soak_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Coding-BR bounded zlog soak test");
MODULE_AUTHOR("Coding-BR");
