// SPDX-License-Identifier: GPL-2.0-only
#include <linux/module.h>
#include <linux/blkdev.h>
#include <linux/fs.h>
#include "zram_drv.h"
const unsigned long zram_layout[] = {
 offsetof(struct block_device, bd_device),
 offsetof(struct block_device, bd_disk),
 offsetof(struct gendisk, private_data),
 offsetof(struct gendisk, fops),
 offsetof(struct zram, init_lock),
 offsetof(struct zram, disksize),
 offsetof(struct zram, backing_dev),
 offsetof(struct zram, disk),
 offsetof(struct zram, bdev),
 offsetof(struct zram, bitmap),
 offsetof(struct zram, nr_pages),
 offsetof(struct file, f_mapping),
 offsetof(struct address_space, host),
 offsetof(struct inode, i_mode),
 offsetof(struct inode, i_size),
 sizeof(struct zram), PAGE_SHIFT,
 offsetof(struct zram, qpace),
 offsetof(struct zram, comp_algs),
 sizeof(struct queue_limits),
 offsetof(struct queue_limits, logical_block_size),
 offsetof(struct queue_limits, physical_block_size),
 offsetof(struct queue_limits, io_min),
 offsetof(struct queue_limits, io_opt),
 offsetof(struct queue_limits, max_hw_discard_sectors),
 offsetof(struct queue_limits, max_write_zeroes_sectors),
 offsetof(struct queue_limits, features),
 offsetof(struct gendisk, major),
 offsetof(struct gendisk, first_minor),
 offsetof(struct gendisk, minors),
 offsetof(struct gendisk, flags),
 offsetof(struct gendisk, disk_name)
};
