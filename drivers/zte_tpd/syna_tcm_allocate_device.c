// SPDX-License-Identifier: GPL-2.0-only
#include <linux/slab.h>
#include "defs.h"
#include "zte_tpd_syna_layout.h"
#include "syna_tcm_buf_alloc_impl.h"
#include "syna_tcm_buf_unlock_impl.h"
#include "syna_tcm_release_impl.h"

static struct lock_class_key syna_tcm_mutex_key;

static __always_inline void syna_tcm_init_mutex(void *mutex)
{
	__mutex_init(mutex, "(struct mutex *)ptr", &syna_tcm_mutex_key);
}

int syna_tcm_allocate_device(struct tcm_dev **out, struct tcm_hw_platform *platform,
			     struct syna_tcm *owner)
{
	struct device *device;
	struct tcm_dev *tcm;
	int ret;

	if (!platform || !platform->read || !platform->write) {
		printk("\0013[error ] %s: Invalid hardware interface\n",
		       "syna_tcm_allocate_device");
		return -241;
	}
	*out = NULL;
	device = syna_request_managed_device();
	if (!device)
		return -243;
	tcm = devm_kmalloc(device, sizeof(*tcm), GFP_KERNEL | __GFP_ZERO);
	if (!tcm)
		return -243;
	tcm->owner = owner;
	tcm->transport = (struct tcm_transport_overlay *)platform;
	tcm->max_write_size = platform->wr_chunk_size;
	tcm->max_read_size = platform->rd_chunk_size;
	tcm->host_max_write_size = platform->wr_chunk_size;
	tcm->host_max_read_size = platform->rd_chunk_size;

	syna_tcm_init_mutex(tcm->mutex_0050);
	syna_tcm_init_mutex(tcm->report_buf.mutex);
	syna_tcm_init_mutex(tcm->resp_buf.mutex);
	syna_tcm_init_mutex(tcm->buffer_0190.mutex);
	syna_tcm_init_mutex(tcm->message_buf.mutex);
	syna_tcm_init_mutex(tcm->buffer_0288.mutex);
	syna_tcm_init_mutex(tcm->buffer_02d0.mutex);
	init_completion(&tcm->command_completion);
	syna_tcm_init_mutex(tcm->mutex_0318);
	syna_tcm_init_mutex(tcm->rw_mutex);

	mutex_lock((struct mutex *)tcm->message_buf.mutex);
	tcm->message_buf.lock_depth++;
	ret = syna_tcm_buf_alloc_impl(&tcm->message_buf, 4);
	syna_tcm_buf_unlock_impl(&tcm->message_buf);
	if (ret < 0) {
		/* The allocation failure path releases only these three buffers. */
		syna_tcm_release_buffer(&tcm->buffer_0190);
		syna_tcm_release_buffer(&tcm->report_buf);
		syna_tcm_release_buffer(&tcm->resp_buf);
		tcm->transport = NULL;
		device = syna_request_managed_device();
		if (device)
			devm_kfree(device, tcm);
		else
			printk("\0013[error ] %s: Invalid managed device\n", "syna_pal_mem_free");
		return -243;
	}
	tcm->timing_01e8 = 100;
	tcm->timing_01ec = 100;
	tcm->timing_0208 = 3000;
	tcm->command_delay_ms = 20;
	tcm->timing_0210 = 50;
	tcm->timing_0214 = 100;
	tcm->timing_0218 = 10;
	*out = tcm;
	return 0;
}
