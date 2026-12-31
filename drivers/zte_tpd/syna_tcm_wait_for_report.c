// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_tcm_wait_for_report(struct tcm_dev *tcm, u8 report,
			     struct tcm_buffer *buffer, int interval_ms,
			     unsigned int timeout_ms)
{
	struct tcm_hw_platform *platform;
	struct mutex *irq_lock;
	u8 code = 0;
	u32 elapsed = (u32)interval_ms;
	bool restore_irq = false;
	int ret;

	if (!tcm || !buffer || tcm->firmware_mode != 1 || !tcm->transport)
		return -241;
	platform = (struct tcm_hw_platform *)tcm->transport;
	irq_lock = (struct mutex *)tcm->mutex_0050;
	if (tcm->transport->flags == 1 && platform->enable_irq) {
		mutex_lock(irq_lock);
		ret = platform->enable_irq(platform, false);
		mutex_unlock(irq_lock);
		restore_irq = ret >= 1;
	}

	for (;;) {
		if (interval_ms >= 1)
			msleep((unsigned int)interval_ms);
		ret = syna_tcm_get_event_data(tcm, &code, buffer);
		if (ret >= 0 && code == report && buffer->data_length)
			break;
		if (elapsed >= timeout_ms)
			break;
		elapsed += (u32)interval_ms;
	}

	if (restore_irq && (tcm->transport->flags & 1) && platform->enable_irq) {
		mutex_lock(irq_lock);
		platform->enable_irq(platform, true);
		mutex_unlock(irq_lock);
	}
	if (elapsed >= timeout_ms && (code != report || !buffer->data_length))
		return -244;
	return ret;
}
