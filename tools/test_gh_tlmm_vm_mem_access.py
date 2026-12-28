#!/usr/bin/env python3
"""Exercise original TLMM descriptor helpers with host-only Gunyah mocks."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/gh_tlmm_vm_mem_access/gh_tlmm_vm_mem_access.c").read_text()
parts = []
for name in ("gh_tlmm_vm_get_acl", "gh_tlmm_vm_get_sgl", "gh_tlmm_vm_mem_share"):
    m = re.search(r"^static (?:struct \w+ \*|int )" + name + r"\(.*?^\}", source, re.M | re.S)
    if not m:
        raise ValueError(name)
    parts.append(m.group())
prefix = r"""
#include <assert.h>
#include <errno.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint16_t gh_vmid_t;
typedef uint32_t gh_memparcel_handle_t;
enum gh_vm_names { GH_SELF_VM, GH_PRIMARY_VM, GH_TRUSTED_VM };
struct gh_acl_entry { uint16_t vmid; uint8_t perms, reserved; } __attribute__((packed));
struct gh_acl_desc { uint32_t n_acl_entries; struct gh_acl_entry acl_entries[]; } __attribute__((packed));
struct gh_sgl_entry { uint64_t ipa_base, size; } __attribute__((packed));
struct gh_sgl_desc { uint32_t n_sgl_entries; uint16_t reserved; struct gh_sgl_entry sgl_entries[]; };
struct gh_tlmm_data { void *dev; };
struct gh_tlmm_vm_info {
    struct gh_tlmm_data *tlmm_data;
    enum gh_vm_names vm_name;
    gh_memparcel_handle_t vm_mem_handle;
    int label;
    uint32_t *iomem_bases, *iomem_sizes, iomem_list_size;
};
#define GH_RM_ACL_R 4
#define GH_RM_ACL_W 2
#define GH_RM_MEM_TYPE_IO 1
#define GFP_KERNEL 0
#define ERR_PTR(n) ((void *)(intptr_t)(n))
#define IS_ERR(p) ((uintptr_t)(p) >= (uintptr_t)-4095)
#define PTR_ERR(p) ((long)(intptr_t)(p))
#define dev_err(...) ((void)0)
#define kfree(p) free(p)
static bool fail_alloc;
static int share_result, share_calls;
static void *kzalloc(size_t n, int flags) { (void)flags; return fail_alloc ? NULL : calloc(1, n); }
static int ghd_rm_get_vmid(enum gh_vm_names name, gh_vmid_t *id) {
    *id = name == GH_PRIMARY_VM ? 7 : 42; return 0;
}
static int ghd_rm_mem_share(int type, int flags, int label, struct gh_acl_desc *acl,
                            struct gh_sgl_desc *sgl, void *attrs, gh_memparcel_handle_t *handle) {
    assert(type == GH_RM_MEM_TYPE_IO && !flags && label == 8 && !attrs);
    assert(acl->n_acl_entries == 2 && sgl->n_sgl_entries == 2);
    share_calls++; *handle = 123; return share_result;
}
"""
suffix = r"""
int main(void) {
    uint32_t bases[] = {0x1000, 0x3000}, sizes[] = {0x100, 0x200};
    struct gh_tlmm_data data = {0};
    struct gh_tlmm_vm_info vm = {&data, GH_TRUSTED_VM, 0, 8, bases, sizes, 2};
    struct gh_acl_desc *acl = gh_tlmm_vm_get_acl(vm.vm_name);
    struct gh_sgl_desc *sgl = gh_tlmm_vm_get_sgl(&vm);
    assert(acl->n_acl_entries == 2 && acl->acl_entries[0].vmid == 42);
    assert(acl->acl_entries[0].perms == GH_RM_ACL_R);
    assert(acl->acl_entries[1].vmid == 7 && acl->acl_entries[1].perms == (GH_RM_ACL_R | GH_RM_ACL_W));
    assert(sgl->n_sgl_entries == 2 && sgl->sgl_entries[0].ipa_base == bases[0]);
    assert(sgl->sgl_entries[1].ipa_base == bases[1] && sgl->sgl_entries[1].size == sizes[1]);
    free(acl); free(sgl);
    assert(gh_tlmm_vm_mem_share(&vm) == 0 && vm.vm_mem_handle == 123 && share_calls == 1);
    share_result = -EIO; vm.vm_mem_handle = 0;
    assert(gh_tlmm_vm_mem_share(&vm) == -EIO && !vm.vm_mem_handle && share_calls == 2);
    /* Record the upstream allocation-error representation without dereferencing it. */
    fail_alloc = true;
    assert(PTR_ERR(gh_tlmm_vm_get_acl(vm.vm_name)) == ENOMEM);
    assert(PTR_ERR(gh_tlmm_vm_get_sgl(&vm)) == ENOMEM);
    puts("PASS: 8 simulated TLMM descriptor checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    d = Path(temp)
    (d / "test.c").write_text("\n".join([prefix, *parts, suffix]))
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
