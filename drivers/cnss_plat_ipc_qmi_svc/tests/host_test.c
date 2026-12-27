#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint32_t u32;
#define GFP_KERNEL 0
#define U32_MAX UINT32_MAX
#define CNSS_PLAT_IPC_QMI_MAX_DATA_SIZE_V01 61440
struct completion { int done; };
struct cnss_plat_ipc_file_data {
    char *name, *buf;
    u32 id, buf_size, file_size, seg_index, seg_len, end;
    struct completion complete;
};
struct cnss_plat_ipc_qmi_svc_ctx { int file_idr, file_idr_lock; };
static struct cnss_plat_ipc_qmi_svc_ctx plat_ipc_qmi_svc;
static int locked, removed;
static void *kmalloc(size_t size, int flags) { return malloc(size); }
static void kfree(void *p) { free(p); }
static void init_completion(struct completion *c) { c->done=0; }
static void mutex_lock(int *l) { assert(!locked); locked=1; }
static void mutex_unlock(int *l) { assert(locked); locked=0; }
static int idr_alloc_cyclic(int *idr, void *p, int start, u32 end, int flags) {
    assert(locked && p && start==0 && end==U32_MAX); return 7;
}
static void *idr_remove(int *idr, u32 id) { assert(locked && id==7); removed++; return NULL; }
#define unlikely(x) (x)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wtype-limits"
#include "functions.inc"
#pragma GCC diagnostic pop
int main(void) {
    char name[]="test", buf[1];
    struct cnss_plat_ipc_file_data *fd;
    assert(cnss_plat_ipc_deinit_file_data(NULL)==-EINVAL);
    fd=cnss_plat_ipc_init_file_data(name,buf,1,0);
    assert(fd && fd->seg_len==0 && fd->seg_index==0 && !fd->end);
    assert(fd->name==name && fd->buf==buf && fd->id==7);
    assert(cnss_plat_ipc_deinit_file_data(fd)==-EINVAL);
    fd=cnss_plat_ipc_init_file_data(name,buf,1,61440);
    assert(fd && fd->seg_len==1);
    fd->end=1;
    assert(cnss_plat_ipc_deinit_file_data(fd)==0);
    fd=cnss_plat_ipc_init_file_data(name,buf,1,61441);
    assert(fd && fd->seg_len==2);
    fd->end=1;
    assert(cnss_plat_ipc_deinit_file_data(fd)==0 && removed==3 && !locked);
    puts("PASS: 8 simulated CNSS IPC file context checks");
    return 0;
}
