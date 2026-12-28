// SPDX-License-Identifier: GPL-2.0-only
/*
 * GIC resume reporting based on the published Qualcomm driver.
 * Copyright (c) 2011, 2014-2016, 2018, 2020-2021, The Linux Foundation.
 * Copyright (c) 2022-2023, Qualcomm Innovation Center, Inc.
 *
 * Additional NX809J behavior is reconstructed for offline review.
 * See docs/msm-show-resume-irq-reconstruction.md.
 */
#include <linux/atomic.h>
#include <linux/cgroup.h>
#include <linux/cred.h>
#include <linux/device.h>
#include <linux/interrupt.h>
#include <linux/io.h>
#include <linux/irqchip/arm-gic-v3.h>
#include <linux/module.h>
#include <linux/of_address.h>
#include <linux/platform_device.h>
#include <linux/rcupdate.h>
#include <linux/sched.h>
#include <linux/slab.h>
#include <linux/syscore_ops.h>
#include <linux/tracepoint.h>
#include <linux/workqueue.h>
#include <trace/hooks/binder.h>
#include <trace/hooks/cpuidle_psci.h>
#include <trace/hooks/signal.h>
#include <trace/hooks/thermal.h>
#include "binder_internal.h"

static void __iomem *base;
static int debug_mask;
module_param(debug_mask, int, 0664);
static atomic_t cpus_in_s2idle = ATOMIC_INIT(0);

static void msm_show_resume_irqs(void)
{
	u32 pending[32], lines, typer, i;

	if (!READ_ONCE(debug_mask) || !base)
		return;
	typer = readl_relaxed(base + GICD_TYPER);
	lines = min(GICD_TYPER_SPIS(typer), 1023u);
	for (i = 0; i * 32 < lines; i++) {
		u32 enabled = readl_relaxed(base + GICD_ICENABLER + i * 4);

		pending[i] = readl_relaxed(base + GICD_ISPENDR + i * 4) & enabled;
	}
	for (i = find_first_bit((unsigned long *)pending, lines);
	     i < lines;
	     i = find_next_bit((unsigned long *)pending, lines, i + 1)) {
		if (i >= 32)
			pr_warn("%s: HWIRQ %u\n", __func__, i);
	}
}

static void gic_s2idle_enter(void *unused, struct cpuidle_device *dev, bool s2idle)
{
	if (s2idle)
		atomic_inc(&cpus_in_s2idle);
}

static void gic_s2idle_exit(void *unused, struct cpuidle_device *dev, bool s2idle)
{
	if (!s2idle)
		return;
	if (atomic_read(&cpus_in_s2idle) == num_online_cpus())
		msm_show_resume_irqs();
	atomic_dec(&cpus_in_s2idle);
}

static struct syscore_ops gic_syscore_ops = {
	.resume = msm_show_resume_irqs,
};

/* The hook can run in atomic context. Each queued event owns its work item. */
struct unfreeze_event {
	const char *reason;
	u32 uid;
	u32 pid;
	struct work_struct work;
};

static struct class unfreeze_class = { .name = "cpufreezer" };
static struct device *unfreeze_dev;
static struct workqueue_struct *unfreeze_queue;
static int event_state;

static void sendevent_handler(struct work_struct *work)
{
	struct unfreeze_event *event = container_of(work, struct unfreeze_event, work);
	char value[100];
	char *envp[] = { value, NULL };

	if (event->pid)
		snprintf(value, sizeof(value), "%sUID=%u:%u",
			 event->reason, event->uid, event->pid);
	else
		snprintf(value, sizeof(value), "%sUID=%u", event->reason, event->uid);
	kobject_uevent_env(&unfreeze_dev->kobj, KOBJ_CHANGE, envp);
	kfree(event);
}

static void queue_unfreeze_event(const char *reason, u32 uid, u32 pid)
{
	struct unfreeze_event *event;

	if (!READ_ONCE(event_state))
		return;
	event = kzalloc(sizeof(*event), GFP_ATOMIC);
	if (!event)
		return;
	event->reason = reason;
	event->uid = uid;
	event->pid = pid;
	INIT_WORK(&event->work, sendevent_handler);
	if (!queue_work(unfreeze_queue, &event->work))
		kfree(event);
}

static ssize_t state_show(struct device *dev, struct device_attribute *attr, char *buf)
{
	return sysfs_emit(buf, "%d\n", READ_ONCE(event_state));
}

static ssize_t state_store(struct device *dev, struct device_attribute *attr,
			   const char *buf, size_t count)
{
	int value, error = kstrtoint(buf, 10, &value);

	if (error)
		return error;
	WRITE_ONCE(event_state, value);
	return count;
}
static DEVICE_ATTR_RW(state);

static ssize_t test_store(struct device *dev, struct device_attribute *attr,
			  const char *buf, size_t count)
{
	char value[100];
	char *envp[] = { value, NULL };

	snprintf(value, sizeof(value), "UID=%s", buf);
	if (READ_ONCE(event_state)) {
		queue_unfreeze_event("KILL", 1000, 0);
		kobject_uevent_env(&dev->kobj, KOBJ_CHANGE, envp);
	}
	return count;
}
static DEVICE_ATTR_WO(test);

static struct attribute *unfreeze_attrs[] = {
	&dev_attr_test.attr, &dev_attr_state.attr, NULL,
};
static const struct attribute_group unfreeze_group = { .attrs = unfreeze_attrs };

struct freeze_snapshot {
	u32 uid;
	pid_t pid;
	bool cgroup1;
	bool cgroup2;
};

/* Layout of the legacy freezer controller in the examined kernel's
 * kernel/cgroup/legacy_freezer.c. Verify against that kernel before reuse.
 */
struct legacy_freezer_state {
	struct cgroup_subsys_state css;
	unsigned int state;
};

static bool task_freeze_snapshot(struct task_struct *task, struct freeze_snapshot *out)
{
	struct css_set *css;
	struct cgroup *group;
	struct legacy_freezer_state *legacy;
	const struct cred *cred;

	if (!task)
		return false;
	rcu_read_lock();
	cred = __task_cred(task);
	css = rcu_dereference(task->cgroups);
	group = css ? READ_ONCE(css->dfl_cgrp) : NULL;
	legacy = css ? (struct legacy_freezer_state *)css->subsys[freezer_cgrp_id] : NULL;
	if (!cred || !group) {
		rcu_read_unlock();
		return false;
	}
	out->uid = __kuid_val(cred->uid);
	out->pid = task_pid_nr(task);
	out->cgroup1 = legacy && !!(READ_ONCE(legacy->state) & 0xe);
	out->cgroup2 = READ_ONCE(group->freezer.freeze);
	rcu_read_unlock();
	return true;
}

static void signal_catch_for_freeze(void *unused, int sig,
				    struct task_struct *killer, struct task_struct *task)
{
	struct freeze_snapshot snapshot;

	if (!task_freeze_snapshot(task, &snapshot))
		return;
	if (sig >= 0 && sig < 12 && (BIT(sig) & 0xa48)) {
		if (snapshot.cgroup1)
			queue_unfreeze_event("KILL", snapshot.uid, snapshot.pid);
		else if (snapshot.cgroup2)
			queue_unfreeze_event("KILL", snapshot.uid, 0);
	}
	if (sig == SIGINT || sig == SIGSTOP || sig == SIGTSTP)
		pr_debug("freeze signal %d pid %d uid %u\n", sig, snapshot.pid, snapshot.uid);
}

static void binder_catch_for_freeze_notify(void *unused, struct binder_proc *proc,
					   struct binder_transaction *transaction,
					   struct task_struct *binder_task,
					   bool pending_async, bool sync)
{
	struct freeze_snapshot snapshot;

	if (!proc || !sync || !task_freeze_snapshot(proc->tsk, &snapshot) ||
	    snapshot.uid <= 10000)
		return;
	if (snapshot.cgroup1 || snapshot.cgroup2)
		queue_unfreeze_event("BINDER", snapshot.uid, 0);
}

static void binder_trans_for_freeze_notify(void *unused, struct binder_proc *target,
					  struct binder_proc *proc,
					  struct binder_thread *thread,
					  struct binder_transaction_data *data)
{
	struct freeze_snapshot snapshot;

	if (!target || !data || !(data->flags & TF_ONE_WAY) ||
	    !task_freeze_snapshot(target->tsk, &snapshot) || snapshot.uid <= 10000)
		return;
	if ((snapshot.cgroup1 || snapshot.cgroup2) &&
	    READ_ONCE(target->alloc.free_async_space) < 0xc801)
		queue_unfreeze_event("BINDER", snapshot.uid, 0);
}

static void zte_thermal_pm_notify_suspend(void *unused, struct thermal_zone_device *tz,
					  int *irq_wakeable)
{
	*irq_wakeable = 1;
}

static int msm_show_resume_probe(struct platform_device *pdev)
{
	int ret;

	if (base)
		return -EBUSY;
	ret = class_register(&unfreeze_class);
	if (ret)
		return ret;
	unfreeze_dev = device_create(&unfreeze_class, NULL, 0, NULL, "unfreezer");
	if (IS_ERR(unfreeze_dev)) {
		ret = PTR_ERR(unfreeze_dev);
		unfreeze_dev = NULL;
		goto err_class;
	}
	/* Publish sysfs only after its workqueue is ready. */
	unfreeze_queue = alloc_workqueue("send_unfreeze_event", __WQ_LEGACY | WQ_MEM_RECLAIM, 1);
	if (!unfreeze_queue) {
		ret = -ENOMEM;
		goto err_device;
	}
	ret = sysfs_create_group(&unfreeze_dev->kobj, &unfreeze_group);
	if (ret)
		goto err_queue;
	base = of_iomap(pdev->dev.of_node, 0);
	if (!base) {
		ret = -ENXIO;
		goto err_group;
	}

	ret = register_trace_android_vh_do_send_sig_info(signal_catch_for_freeze, NULL);
	if (ret)
		goto err_map;
	ret = register_trace_android_vh_binder_proc_transaction_finish(
			binder_catch_for_freeze_notify, NULL);
	if (ret)
		goto err_signal;
	ret = register_trace_android_vh_binder_trans(binder_trans_for_freeze_notify, NULL);
	if (ret)
		goto err_binder_finish;
	ret = register_trace_android_vh_thermal_pm_notify_suspend(
			zte_thermal_pm_notify_suspend, NULL);
	if (ret)
		goto err_binder_trans;
	ret = register_trace_prio_android_vh_cpuidle_psci_enter(
			gic_s2idle_enter, NULL, INT_MAX);
	if (ret)
		goto err_thermal;
	ret = register_trace_prio_android_vh_cpuidle_psci_exit(
			gic_s2idle_exit, NULL, INT_MAX);
	if (ret)
		goto err_enter;
	register_syscore_ops(&gic_syscore_ops);
	return 0;

err_enter:
	unregister_trace_android_vh_cpuidle_psci_enter(gic_s2idle_enter, NULL);
err_thermal:
	unregister_trace_android_vh_thermal_pm_notify_suspend(zte_thermal_pm_notify_suspend, NULL);
err_binder_trans:
	unregister_trace_android_vh_binder_trans(binder_trans_for_freeze_notify, NULL);
err_binder_finish:
	unregister_trace_android_vh_binder_proc_transaction_finish(binder_catch_for_freeze_notify, NULL);
err_signal:
	unregister_trace_android_vh_do_send_sig_info(signal_catch_for_freeze, NULL);
	tracepoint_synchronize_unregister();
err_map:
	iounmap(base);
	base = NULL;
err_group:
	sysfs_remove_group(&unfreeze_dev->kobj, &unfreeze_group);
err_queue:
	destroy_workqueue(unfreeze_queue);
	unfreeze_queue = NULL;
err_device:
	/* This private class owns exactly one device with dev_t 0. */
	device_destroy(&unfreeze_class, 0);
	unfreeze_dev = NULL;
err_class:
	class_unregister(&unfreeze_class);
	return ret;
}

static void msm_show_resume_remove(struct platform_device *pdev)
{
	unregister_syscore_ops(&gic_syscore_ops);
	unregister_trace_android_vh_cpuidle_psci_exit(gic_s2idle_exit, NULL);
	unregister_trace_android_vh_cpuidle_psci_enter(gic_s2idle_enter, NULL);
	unregister_trace_android_vh_thermal_pm_notify_suspend(zte_thermal_pm_notify_suspend, NULL);
	unregister_trace_android_vh_binder_trans(binder_trans_for_freeze_notify, NULL);
	unregister_trace_android_vh_binder_proc_transaction_finish(binder_catch_for_freeze_notify, NULL);
	unregister_trace_android_vh_do_send_sig_info(signal_catch_for_freeze, NULL);
	tracepoint_synchronize_unregister();
	sysfs_remove_group(&unfreeze_dev->kobj, &unfreeze_group);
	destroy_workqueue(unfreeze_queue);
	unfreeze_queue = NULL;
	/* This private class owns exactly one device with dev_t 0. */
	device_destroy(&unfreeze_class, 0);
	unfreeze_dev = NULL;
	class_unregister(&unfreeze_class);
	iounmap(base);
	base = NULL;
}

static const struct of_device_id msm_show_resume_match_table[] = {
	{ .compatible = "qcom,show-resume-irqs" },
	{ }
};
MODULE_DEVICE_TABLE(of, msm_show_resume_match_table);

static struct platform_driver msm_show_resume_dev_driver = {
	.probe = msm_show_resume_probe,
	.remove = msm_show_resume_remove,
	.driver = {
		.name = "show-resume-irqs",
		.of_match_table = msm_show_resume_match_table,
	},
};
module_platform_driver(msm_show_resume_dev_driver);

MODULE_DESCRIPTION("NX809J resume IRQ and freezer event reconstruction");
MODULE_LICENSE("GPL");
