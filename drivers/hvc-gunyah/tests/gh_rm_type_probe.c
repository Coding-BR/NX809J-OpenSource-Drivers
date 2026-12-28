// SPDX-License-Identifier: GPL-2.0-only
// Type comparison only. Never load this probe.
#include <linux/module.h>
#include <linux/gunyah/gh_rm_drv.h>
int gh_rm_register_notifier(struct notifier_block *nb) { return -ENOSYS; }
int gh_rm_unregister_notifier(struct notifier_block *nb) { return -ENOSYS; }
int ghd_rm_get_vmid(enum gh_vm_names vm_name, gh_vmid_t *vmid) { return -ENOSYS; }
int gh_rm_get_vm_name(gh_vmid_t vmid, enum gh_vm_names *vm_name) { return -ENOSYS; }
int gh_rm_console_open(gh_vmid_t vmid) { return -ENOSYS; }
int gh_rm_console_close(gh_vmid_t vmid) { return -ENOSYS; }
int gh_rm_console_write(gh_vmid_t vmid, const char *buf, size_t size) { return -ENOSYS; }
int gh_rm_console_flush(gh_vmid_t vmid) { return -ENOSYS; }
EXPORT_SYMBOL_GPL(gh_rm_register_notifier);
EXPORT_SYMBOL_GPL(gh_rm_unregister_notifier);
EXPORT_SYMBOL_GPL(ghd_rm_get_vmid);
EXPORT_SYMBOL_GPL(gh_rm_get_vm_name);
EXPORT_SYMBOL_GPL(gh_rm_console_open);
EXPORT_SYMBOL_GPL(gh_rm_console_close);
EXPORT_SYMBOL_GPL(gh_rm_console_write);
EXPORT_SYMBOL_GPL(gh_rm_console_flush);
MODULE_LICENSE("GPL");
