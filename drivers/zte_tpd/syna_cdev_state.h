// SPDX-License-Identifier: GPL-2.0-only
#ifndef SYNA_CDEV_STATE_H
#define SYNA_CDEV_STATE_H
#include <linux/list.h>
#include <linux/platform_device.h>
#include <linux/slab.h>
#include <linux/time64.h>
#include <linux/wait.h>
#include "defs.h"

/* Fields used by the character-device open and report queue paths. */
struct syna_cdev_state_view {
	struct tcm_dev *tcm;
	u8 reserved_0008[0x384 - 8];
	u32 open_count;
	u8 reserved_0388[0x4f0 - 0x388];
	u32 report_count;
	u32 reserved_04f4;
	struct list_head reports;
	wait_queue_head_t wait;
	u8 reserved_after_wait[0x584 - 0x508 - sizeof(wait_queue_head_t)];
	u8 open_flag_0584;
};

struct syna_cdev_report_node {
	struct list_head link;
	void *data;
	u32 size;
	u32 reserved_1c;
	struct timespec64 timestamp;
};

static_assert(offsetof(struct syna_cdev_state_view, open_count) == 0x384);
static_assert(offsetof(struct syna_cdev_state_view, report_count) == 0x4f0);
static_assert(offsetof(struct syna_cdev_state_view, reports) == 0x4f8);
static_assert(offsetof(struct syna_cdev_state_view, open_flag_0584) == 0x584);
static_assert(offsetof(struct syna_cdev_report_node, data) == 0x10);
static_assert(offsetof(struct syna_cdev_report_node, size) == 0x18);
static_assert(offsetof(struct syna_cdev_report_node, timestamp) == 0x20);
static_assert(sizeof(struct syna_cdev_report_node) == 0x30);
static_assert(offsetof(struct syna_cdev_state_view, wait) == 0x508);


/* The caller holds the report-queue mutex. */
static __always_inline void syna_cdev_clear_reports(struct syna_cdev_state_view *state)
{
	struct syna_cdev_report_node *node, *next;

	list_for_each_entry_safe(node, next, &state->reports, link) {
		list_del(&node->link);
		kfree(node->data);
		kfree(node);
		if (state->report_count)
			state->report_count--;
	}
}

static __always_inline struct syna_cdev_state_view *syna_cdev_state(void)
{
	struct platform_device *pdev = (void *)(unsigned long)g_cdev_data;

	return pdev ? platform_get_drvdata(pdev) : NULL;
}

#endif
