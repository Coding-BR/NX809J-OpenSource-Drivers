#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include <errno.h>
#include <stdio.h>
typedef uint64_t dma_addr_t;
struct msm_audio_fd_data {
    int fd; dma_addr_t paddr; size_t plen; bool hyp_assign;
    struct msm_audio_fd_data *next;
};
struct list_head { struct msm_audio_fd_data *first; };
static struct { int list_mutex; struct list_head fd_list; } msm_audio_ion_fd_list;
static void mutex_lock(int *lock) { assert(!*lock); *lock = 1; }
static void mutex_unlock(int *lock) { assert(*lock); *lock = 0; }
#define list_for_each_entry(pos, head, member) for ((pos) = (head)->first; (pos); (pos) = (pos)->next)
#define pr_debug(...) ((void)0)
#define pr_err(...) ((void)0)
#include "functions.inc"
int main(void) {
    struct msm_audio_fd_data b = { .fd=8, .paddr=0x2000, .plen=128 };
    struct msm_audio_fd_data a = { .fd=4, .paddr=0x1000, .plen=64, .next=&b };
    dma_addr_t addr=0; size_t len=0; int fd=-1;
    msm_audio_ion_fd_list.fd_list.first=&a;
    assert(msm_audio_get_phy_addr(4, &addr, &len)==0 && addr==0x1000 && len==64);
    assert(msm_audio_get_phy_addr(8, &addr, &len)==0 && addr==0x2000 && len==128);
    assert(msm_audio_get_phy_addr(9, &addr, &len)==-EINVAL);
    assert(msm_audio_get_phy_addr(4, NULL, &len)==-EINVAL);
    assert(msm_audio_get_handle_from_phy_addr(&fd,0x1000,64)==0 && fd==4);
    assert(msm_audio_get_handle_from_phy_addr(&fd,0x1000,63)==-EINVAL);
    assert(msm_audio_set_hyp_assign(8,true)==0 && b.hyp_assign);
    assert(msm_audio_set_hyp_assign(8,false)==0 && !b.hyp_assign);
    assert(msm_audio_set_hyp_assign(9,true)==-EINVAL);
    puts("PASS: 9 simulated audio DMA lookup checks");
    return 0;
}
