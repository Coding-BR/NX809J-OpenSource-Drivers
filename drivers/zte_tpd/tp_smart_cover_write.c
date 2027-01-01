// SPDX-License-Identifier: GPL-2.0-only
#include "zte_tpd_cfi.h"

__nocfi ssize_t tp_smart_cover_write(struct file *file, const char __user *buffer,
                       size_t count, loff_t *offset)
{
    struct ztp_device *cdev = (struct ztp_device *)tpd_cdev;
    typeof(cdev->slot_smart_cover_write) callback;
    unsigned int value;

    (void)file;
    (void)offset;
    if (kstrtouint_from_user(buffer, count, 10, &value))
        return -EINVAL;
    printk(unk_328A8, "tp_smart_cover_write", value);
    callback = cdev->slot_smart_cover_write;
    if (callback) {
        if (*(u32 *)((char *)callback - sizeof(u32)) != 0x6af8b499)
            zte_tpd_cfi_fail_x8(callback, 0x6af8b499);
        callback(cdev, !!value);
    }
    return count;
}
