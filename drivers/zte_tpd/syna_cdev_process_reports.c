// SPDX-License-Identifier: GPL-2.0-only
#include <linux/overflow.h>
#include <linux/timekeeping.h>
#include "syna_cdev_state.h"

#define SYNA_CDEV_FIFO_LIMIT 1200U

/* The report queue lock protects the list and its frame count. */
static __always_inline int syna_cdev_enqueue_report(struct syna_cdev_state_view *state,
				    const u8 *packet, u32 size)
{
	struct syna_cdev_report_node *node;
	struct list_head *prev;
	struct syna_hw_interface *hw;
	u32 count;

	mutex_lock(&qword_316D0);
	count = state->report_count;
	if (count >= SYNA_CDEV_FIFO_LIMIT) {
		if (list_empty(&state->reports)) {
			mutex_unlock(&qword_316D0);
			return -EINVAL;
		}
		node = list_first_entry(&state->reports, struct syna_cdev_report_node, link);
		if (!__list_del_entry_valid(&node->link)) {
			mutex_unlock(&qword_316D0);
			return -EINVAL;
		}
		__list_del(node->link.prev, node->link.next);
		node->link.next = LIST_POISON1;
		node->link.prev = LIST_POISON2;
		kfree(node->data);
		kfree(node);
		syna_cdev_push_data_to_fifo_pre_remaining_frames = count;
		state->report_count = --count;
	} else if (syna_cdev_push_data_to_fifo_pre_remaining_frames >=
		   (int)SYNA_CDEV_FIFO_LIMIT) {
		syna_cdev_push_data_to_fifo_pre_remaining_frames = count;
	}

	node = kmalloc(sizeof(*node), GFP_KERNEL);
	if (!node)
		goto no_memory;
	node->data = kmalloc(size, GFP_KERNEL);
	if (!node->data) {
		kfree(node);
		goto no_memory;
	}
	node->size = size;
	memcpy(node->data, packet, size);
	ktime_get_real_ts64(&node->timestamp);
	if (!__list_add_valid(&node->link, state->reports.prev, &state->reports)) {
		kfree(node->data);
		kfree(node);
		mutex_unlock(&qword_316D0);
		return -EINVAL;
	}
	prev = state->reports.prev;
	state->reports.prev = &node->link;
	node->link.next = &state->reports;
	node->link.prev = prev;
	WRITE_ONCE(prev->next, &node->link);
	state->report_count = ++count;
	hw = ((struct syna_tcm *)state)->hw_if;
	if (count > (u32)qword_31708 - 1 && hw &&
	    hw->tcm_platform.enable_irq)
		hw->tcm_platform.enable_irq(&hw->tcm_platform, false);
	mutex_unlock(&qword_316D0);
	wake_up_interruptible(&state->wait);
	return 0;

no_memory:
	mutex_unlock(&qword_316D0);
	return -ENOMEM;
}

int syna_cdev_process_reports(u8 code, const u8 *payload, u32 length,
			      void *context)
{
	struct syna_cdev_state_view *state = context;
	struct tcm_dev *tcm;
	struct device *device;
	u8 *packet, *prefix_data = NULL;
	u32 prefix, size, total;
	int ret;

	if (!state || !payload)
		return -EINVAL;
	tcm = state->tcm;
	prefix = (s32)(qword_31700 >> 32) > 0 ? qword_31700 >> 32 : 0;
	if ((prefix && !tcm) || check_add_overflow(length, 3U, &size) ||
	    check_add_overflow(size, prefix, &total) || (s32)total <= 0)
		return -EINVAL;

	device = syna_request_managed_device();
	if (!device)
		return -ENOMEM;
	packet = devm_kmalloc(device, total, GFP_KERNEL | __GFP_ZERO);
	if (!packet)
		return -ENOMEM;
	if (prefix) {
		device = syna_request_managed_device();
		if (!device)
			goto prefix_failed;
		prefix_data = devm_kmalloc(device, prefix, GFP_KERNEL | __GFP_ZERO);
		if (!prefix_data)
			goto prefix_failed;
		if (prefix > 1) {
			prefix_data[0] = tcm->prediction_marker;
			prefix_data[1] = tcm->prediction_marker >> 8;
		}
		if (prefix > 2)
			prefix_data[2] = tcm->marker_byte;
	}
	packet[0] = code;
	packet[1] = length;
	packet[2] = length >> 8;
	memcpy(packet + 3, payload, length);
	if (prefix)
		memcpy(packet + size, prefix_data, prefix);
	ret = syna_cdev_enqueue_report(state, packet, total);

	device = syna_request_managed_device();
	if (device && prefix_data)
		devm_kfree(device, prefix_data);
	device = syna_request_managed_device();
	if (device)
		devm_kfree(device, packet);
	return ret;

prefix_failed:
	device = syna_request_managed_device();
	if (device)
		devm_kfree(device, packet);
	return -ENOMEM;
}
