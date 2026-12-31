// SPDX-License-Identifier: GPL-2.0-only
/* Offline reconstruction of the observed RichTap file callbacks.
 * Registration remains pending the mmap and ioctl reconstruction.
 */
static __used noinline int richtap_file_open(struct inode *inode, struct file *file)
{
	if (!try_module_get(THIS_MODULE))
		return -ENODEV;
	file->private_data = g_aw_haptic;
	return 0;
}

static __used noinline int richtap_file_release(struct inode *inode, struct file *file)
{
	module_put(THIS_MODULE);
	return 0;
}

static __used noinline ssize_t richtap_read(struct file *file, char __user *buf,
					   size_t count, loff_t *pos)
{
	return 0;
}

static __used noinline ssize_t richtap_write(struct file *file, const char __user *buf,
					    size_t count, loff_t *pos)
{
	return count;
}
