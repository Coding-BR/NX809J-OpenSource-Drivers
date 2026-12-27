#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
typedef uint8_t u8;
typedef uint32_t u32;
#define __iomem
#define GFP_KERNEL 0
#define ALIGN_DOWN(x, a) ((x) & ~((a) - 1))
#define ALIGN(x, a) (((x) + (a) - 1) & ~((a) - 1))
#define pr_err(...) ((void)0)
struct qfprom_priv { void *qfpraw, *qfpconf, *qfpcorrected; };
static bool read_raw_data, fail_alloc;
static int reads;
static void *kzalloc(size_t n, int flags)
{ (void)flags; return fail_alloc ? NULL : calloc(1, n ? n : 1); }
static void kfree(void *p) { free(p); }
static u32 readl_relaxed(const void *p)
{ u32 v; assert(!((uintptr_t)p % 4)); reads++; memcpy(&v, p, sizeof(v)); return v; }
#include "functions.inc"
int main(void)
{
    _Alignas(4) u8 corrected[16], raw[16], out[8] = { 0 };
    struct qfprom_priv priv = { raw, NULL, corrected };
    for (int i = 0; i < 16; i++) { corrected[i] = i; raw[i] = i + 32; }
    assert(!qfprom_reg_read(&priv, 1, out, 6) && reads == 2 && !memcmp(out, corrected + 1, 6));
    read_raw_data = true;
    assert(!qfprom_reg_read(&priv, 4, out, 4) && reads == 3 && !memcmp(out, raw + 4, 4));
    priv.qfpraw = NULL;
    assert(!qfprom_reg_read(&priv, 3, out, 2) && reads == 5 && !memcmp(out, corrected + 3, 2));
    fail_alloc = true;
    assert(qfprom_reg_read(&priv, 0, out, 4) == -ENOMEM && reads == 5);
    puts("PASS: 4 simulated QFPROM read checks");
}
