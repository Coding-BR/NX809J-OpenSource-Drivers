#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stddef.h>
typedef uint64_t dma_addr_t;
struct audio_gpr_pkt {
    struct { struct { uint32_t shm_addr_lsw, shm_addr_msw, mem_size_bytes; } mmap_payload; } audpkt_mem_map;
};
static int result, calls;
static dma_addr_t address;
static size_t length;
static int msm_audio_get_handle_from_phy_addr(int *fd, dma_addr_t paddr, size_t len) {
    ++calls; address=paddr; length=len;
    if (!result) *fd=42;
    return result;
}
#define AUDIO_PKT_ERR(...) ((void)0)
#include "functions.inc"
int main(void) {
    struct audio_gpr_pkt p={.audpkt_mem_map.mmap_payload={.shm_addr_lsw=0x1234,.shm_addr_msw=2,.mem_size_bytes=4096}};
    assert(audpkt_chk_and_update_handle(&p)==0);
    assert(calls==1 && address==UINT64_C(0x200001234) && length==4096);
    assert(p.audpkt_mem_map.mmap_payload.shm_addr_lsw==42 && p.audpkt_mem_map.mmap_payload.shm_addr_msw==0);
    result=-5; p.audpkt_mem_map.mmap_payload.shm_addr_lsw=7; p.audpkt_mem_map.mmap_payload.shm_addr_msw=3;
    assert(audpkt_chk_and_update_handle(&p)==-5 && p.audpkt_mem_map.mmap_payload.shm_addr_lsw==7 && p.audpkt_mem_map.mmap_payload.shm_addr_msw==3);
    puts("PASS: 4 simulated audio packet handle checks");
    return 0;
}
