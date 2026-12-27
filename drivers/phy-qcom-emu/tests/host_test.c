#include <stddef.h>
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef uint32_t u32;
#define BIT(n) (1UL << (n))
#define container_of(p,t,m) ((t *)((char *)(p)-offsetof(t,m)))
struct usb_phy { void *dev; };
struct qcusb_emu_phy { struct usb_phy phy; void *dev; void *base, *qscratch_base; int *emu_init_seq; int emu_init_seq_len; };
#define dev_dbg(...) ((void)0)
#define dev_info(...) ((void)0)
static int sleeps;
static void usleep_range(int a, int b) { assert(a == 10000 && b == 12000); ++sleeps; }
static u32 readl_relaxed(void *p) { return *(u32 *)p; }
static void writel_relaxed(u32 v, void *p) { *(u32 *)p = v; }
#include "constants.inc"
#include "functions.inc"
int main(void) {
    u32 regs[32] = {0}, scratch[8] = {BIT(28)};
    int seq[] = {0x55, 0x40, 0xaa, 0x44};
    struct qcusb_emu_phy q = {{0}, 0, regs, scratch, seq, 4};
    assert(qcusb_emu_phy_init(&q.phy) == 0);
    assert(regs[0x40/4] == 0x55 && regs[0x44/4] == 0xaa);
    assert(regs[0x04/4] == 0 && regs[0x14/4] == 9);
    assert(!(regs[0x34/4] & BIT(25)) && !(scratch[0x10/4] & BIT(28)));
    assert(sleeps == 9);
    puts("PASS: 6 simulated USB emulation PHY checks");
}
