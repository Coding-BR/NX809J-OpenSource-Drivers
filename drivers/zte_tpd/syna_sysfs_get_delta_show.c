// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"
#include "syna_tcm_release_impl.h"
#include <linux/overflow.h>
#include <linux/unaligned.h>

extern int syna_tcm_wait_for_report(struct tcm_dev *tcm, u8 report,
				    struct tcm_buffer *buffer, int interval_ms,
				    unsigned int timeout_ms);

/* The sysfs directory is a child of the platform device's kobject. */
static void delta_irq(struct tcm_dev *tcm, bool enable)
{
	struct tcm_hw_platform *platform;
	struct mutex *lock;

	if (!tcm || !tcm->transport)
		return;
	platform = (struct tcm_hw_platform *)tcm->transport;
	if (!platform->enable_irq)
		return;
	lock = (struct mutex *)tcm->mutex_0050;
	mutex_lock(lock);
	platform->enable_irq(platform, enable);
	mutex_unlock(lock);
}

/* Each row is logged by the stock interface. The sysfs response is a status. */
static void delta_log_row(struct tcm_dev *tcm, const u8 **samples)
{
	struct device *device;
	char *row = NULL;
	u32 columns = tcm->num_of_image_cols, bytes, col;
	size_t capacity;

	device = syna_request_managed_device();
	if (!device)
		printk("\0013[error] %s: Invalid managed device\n", "syna_pal_mem_alloc");
	if (device) {
		if (!check_mul_overflow(columns, 6U, &bytes) && (s32)bytes > 0)
			row = devm_kmalloc(device, bytes, GFP_KERNEL | __GFP_ZERO);
		else
			printk("\0013[error] %s: Invalid parameter\n", "syna_pal_mem_alloc");
	}
	if (row) {
		capacity = bytes;
		for (col = 0; col < columns; col++, *samples += 2) {
			char value[6];
			size_t used, len;

			snprintf(value, sizeof(value), "%4d ", (s16)get_unaligned_le16(*samples));
			used = strnlen(row, capacity);
			len = strnlen(value, sizeof(value));
			if (used < capacity) {
				len = min(len, capacity - used - 1);
				memcpy(row + used, value, len);
				row[used + len] = '\0';
			}
		}
	} else {
		/* Advance without dereferencing on an allocation failure. */
		*samples += (size_t)columns * 2;
	}
	printk("\0016[info ] %s: %s\n", "syna_sysfs_get_delta_show", row);
	device = syna_request_managed_device();
	if (device && row)
		devm_kfree(device, row);
}

ssize_t syna_sysfs_get_delta_show(struct kobject *kobj,
				  struct kobj_attribute *attr, char *buf)
{
	struct syna_tcm *owner;
	struct tcm_dev *tcm;
	struct tcm_buffer report = { 0 };
	u32 frames = 0, failures = 0;

	if (!buf)
		return -EINVAL;
	if (!kobj || !kobj->parent)
		return -EINVAL;
	owner = dev_get_drvdata(kobj_to_dev(kobj->parent));
	if (!owner)
		return -EINVAL;
	tcm = owner->tcm_dev;
	if (syna_tcm_enable_report(tcm, 18, true, 10) < 0)
		return scnprintf(buf, PAGE_SIZE, "Fail to enable report %x\n", 18);
	delta_irq(tcm, false);
	mutex_init((struct mutex *)report.mutex);
	do {
		int ret = syna_tcm_wait_for_report(tcm, 18, &report, 100, 1000);

		if (ret >= 0 && report.data_length) {
			u64 needed;
			const u8 *samples = report.data;
			u32 row;

			printk("\0016[info ] %s: Delta Frame %d ...\n",
			       "syna_sysfs_get_delta_show", ++frames);
			if (!tcm || !tcm->num_of_image_rows)
				continue;
			needed = (u64)tcm->num_of_image_rows * tcm->num_of_image_cols;
			/* Reject short reports before reading samples. */
			if (!samples || needed > report.data_length / 2 ||
			    needed > report.buf_size / 2)
				continue;
			for (row = 0; row < tcm->num_of_image_rows; row++)
				delta_log_row(tcm, &samples);
		} else {
			failures++;
		}
	} while (frames <= 1 && failures < 5);
	syna_tcm_enable_report(tcm, 18, false, 10);
	delta_irq(tcm, true);
	syna_tcm_release_buffer(&report);
	return scnprintf(buf, PAGE_SIZE, "Done\n");
}
