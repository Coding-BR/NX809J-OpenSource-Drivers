// SPDX-License-Identifier: GPL-2.0-only
/* Offline reconstruction of the RichTap mmap callback. */
#include <linux/mm.h>
#include <linux/sched.h>

static __used noinline int richtap_file_mmap(struct file *file,
					    struct vm_area_struct *vma)
{
	struct aw_haptic *aw_haptic;
	pgprot_t expected;
	int ret;

	if (!file || !vma || !current->mm || !file->private_data)
		return -EINVAL;
	aw_haptic = file->private_data;
	if (!aw_haptic->start_buf)
		return -ENODEV;
	expected = vm_get_page_prot(current->mm->def_flags | 0xfbUL);
	if (pgprot_val(vma->vm_page_prot) != pgprot_val(expected))
		return -EPERM;
	if (vma->vm_end - vma->vm_start != (PAGE_SIZE << RICHTAP_MMAP_PAGE_ORDER))
		return -ENOMEM;

	ret = remap_pfn_range(vma, vma->vm_start, virt_to_pfn(aw_haptic->start_buf),
			      PAGE_SIZE << RICHTAP_MMAP_PAGE_ORDER, vma->vm_page_prot);
	if (ret)
		dev_err(aw_haptic->dev, "Error mmap failed\n");
	return ret;
}
