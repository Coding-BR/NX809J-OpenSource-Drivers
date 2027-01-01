// SPDX-License-Identifier: GPL-2.0-only
#include <linux/cdev.h>
#include <linux/device.h>
#include "syna_cdev_state.h"

struct syna_cdev_remove_view {
	u8 reserved_0000[0x2f8];
	struct cdev cdev;
	u8 reserved_after_cdev[0x380 - 0x2f8 - sizeof(struct cdev)];
	dev_t devt;
	u32 reserved_0384;
	struct class *class;
	struct device *device;
};
static_assert(offsetof(struct syna_cdev_remove_view, cdev) == 0x2f8);
static_assert(offsetof(struct syna_cdev_remove_view, devt) == 0x380);
static_assert(offsetof(struct syna_cdev_remove_view, class) == 0x388);
static_assert(offsetof(struct syna_cdev_remove_view, device) == 0x390);

void syna_cdev_remove(struct syna_tcm *tcm)
{
	struct syna_cdev_state_view *state = (void *)tcm;
	struct syna_cdev_remove_view *view = (void *)tcm;
	struct device *managed;

	if (!tcm)
		return;
	mutex_lock((struct mutex *)&qword_316D0);
	syna_cdev_clear_reports(state);
	mutex_unlock((struct mutex *)&qword_316D0);
	state->open_count = 0;
	if (view->device) {
		device_destroy(view->class, view->devt);
		class_destroy(view->class);
		cdev_del(&view->cdev);
		unregister_chrdev_region(view->devt, 1);
	}
	managed = syna_request_managed_device();
	if (managed && qword_31658)
		devm_kfree(managed, (void *)(unsigned long)qword_31658);
	qword_31660 = 0;
	qword_31698 &= ~0xffULL;
	view->class = NULL;
	view->device = NULL;
	g_cdev_data = 0;
}
