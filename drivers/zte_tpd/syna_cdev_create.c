// SPDX-License-Identifier: GPL-2.0-only
#include <linux/cdev.h>
#include <linux/fs.h>
#include <linux/module.h>
#include <linux/wait.h>
#include "syna_cdev_state.h"

static int syna_cdev_major;
extern ssize_t syna_cdev_read(struct file *, char __user *, size_t, loff_t *);
extern ssize_t syna_cdev_write(struct file *, const char __user *, size_t, loff_t *);
extern loff_t syna_cdev_llseek(struct file *, loff_t, int);
extern __int64 syna_cdev_ioctls(__int64, unsigned char, unsigned __int64);
extern int syna_mmap(struct file *, struct vm_area_struct *);
extern char *syna_cdev_devnode(const struct device *, umode_t *);

struct syna_cdev_registration {
	u8 reserved_0000[0x2f8];
	struct cdev cdev;
	u8 reserved_after_cdev[0x380 - 0x2f8 - sizeof(struct cdev)];
	dev_t devt;
	u32 open_count;
	struct class *class;
	struct device *device;
	u8 reserved_0398[0x4f8 - 0x398];
	struct list_head reports;
	wait_queue_head_t wait;
};
static_assert(offsetof(struct syna_cdev_registration, cdev) == 0x2f8);
static_assert(offsetof(struct syna_cdev_registration, devt) == 0x380);
static_assert(offsetof(struct syna_cdev_registration, class) == 0x388);
static_assert(offsetof(struct syna_cdev_registration, reports) == 0x4f8);
static_assert(offsetof(struct syna_cdev_registration, wait) == 0x508);

static long syna_cdev_ioctl(struct file *file, unsigned int cmd, unsigned long arg)
{
	return syna_cdev_ioctls((long)file, (u8)cmd, arg);
}

static const struct file_operations syna_cdev_fops = {
	.owner = THIS_MODULE,
	.open = syna_cdev_open,
	.release = syna_cdev_release,
	.read = syna_cdev_read,
	.write = syna_cdev_write,
	.llseek = syna_cdev_llseek,
	.unlocked_ioctl = syna_cdev_ioctl,
	.compat_ioctl = syna_cdev_ioctl,
	.poll = syna_poll,
	.mmap = syna_mmap,
};

int syna_cdev_create(struct syna_tcm *tcm, struct platform_device *pdev)
{
	struct syna_cdev_registration *reg = (void *)tcm;
	struct class *class;
	struct device *device;
	int ret;

	if (!tcm || !pdev)
		return -EINVAL;
	g_cdev_data = (long)pdev;
	qword_31708 = 0;
	qword_31710 = 0;
	qword_31700 = 0;
	qword_31698 = 0;
	qword_31658 = 0;
	qword_31660 = 0;
	reg->class = NULL;
	reg->device = NULL;
	mutex_init((struct mutex *)&qword_316A0);
	mutex_init((struct mutex *)&qword_316D0);
	mutex_init((struct mutex *)&qword_31668);

	if (syna_cdev_major) {
		reg->devt = MKDEV(syna_cdev_major, 0);
		ret = register_chrdev_region(reg->devt, 1, "synaptics_tcm");
	} else {
		ret = alloc_chrdev_region(&reg->devt, 0, 1, "synaptics_tcm");
		if (!ret)
			syna_cdev_major = MAJOR(reg->devt);
	}
	if (ret < 0)
		return ret;

	cdev_init(&reg->cdev, &syna_cdev_fops);
	reg->cdev.owner = THIS_MODULE;
	ret = cdev_add(&reg->cdev, reg->devt, 1);
	if (ret < 0)
		goto unregister;

	class = class_create("synaptics_tcm");
	if (IS_ERR(class)) {
		ret = PTR_ERR(class);
		goto delete_cdev;
	}
	class->devnode = syna_cdev_devnode;
	device = device_create(class, NULL, reg->devt, NULL, "tcm%d", MINOR(reg->devt));
	if (IS_ERR(device)) {
		/* The stock path returns -ENOENT for any device_create error. */
		ret = -ENOENT;
		class_destroy(class);
		goto delete_cdev;
	}
	reg->device = device;
	reg->class = class;
	reg->open_count = 0;
	INIT_LIST_HEAD(&reg->reports);
	init_waitqueue_head(&reg->wait);
	return 0;

delete_cdev:
	cdev_del(&reg->cdev);
unregister:
	unregister_chrdev_region(reg->devt, 1);
	return ret;
}
