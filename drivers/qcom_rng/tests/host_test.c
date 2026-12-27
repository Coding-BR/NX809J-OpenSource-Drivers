/* SPDX-License-Identifier: GPL-2.0 */
#include <assert.h>
#include <errno.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;
typedef uint32_t u32;
#define PRNG_DATA_OUT 0
#define PRNG_STATUS 4
#define PRNG_LFSR_CFG 0x100
#define PRNG_CONFIG 0x104
#define PRNG_LFSR_CFG_MASK 0xffff
#define PRNG_LFSR_CFG_CLOCKS 0xdddd
#define PRNG_CONFIG_HW_ENABLE 2
#define PRNG_STATUS_DATA_AVAIL 1
#define WORD_SZ 4
struct mutex { int held; };
struct qcom_rng { struct mutex lock; unsigned char *base; void *clk; };
struct qcom_rng_ctx { struct qcom_rng *rng; };
struct crypto_rng { struct qcom_rng_ctx ctx; };
static u32 registers[66], words[8];
static int index_word, poll_error, clock_error, clock_on, writes;
static u32 readl_relaxed(void *p) {
    if (p == &registers[0]) return words[index_word++];
    return *(u32 *)p;
}
static void writel(u32 v, void *p) { *(u32 *)p = v; writes++; }
#define readl_poll_timeout(addr, val, condition, delay, timeout) \
    ({ (val) = *(u32 *)(addr); poll_error ? poll_error : ((condition) ? 0 : -ETIMEDOUT); })
static int clk_prepare_enable(void *clk) {
    if (clock_error) return clock_error;
    clock_on++; return 0;
}
static void clk_disable_unprepare(void *clk) { assert(clock_on == 1); clock_on--; }
static void mutex_lock(struct mutex *m) { assert(!m->held); m->held = 1; }
static void mutex_unlock(struct mutex *m) { assert(m->held); m->held = 0; }
static struct qcom_rng_ctx *crypto_rng_ctx(struct crypto_rng *tfm) { return &tfm->ctx; }
#include "under_test.inc"
int main(void) {
    struct qcom_rng rng = {.base = (unsigned char *)registers};
    struct crypto_rng tfm = {.ctx = {.rng = &rng}};
    u8 out[9] = {0};
    int n = 0;
    registers[1] = 1; words[0] = 0x44332211; words[1] = 0x88776655;
    assert(qcom_rng_read(&rng, out, 7) == 7);
    assert(!memcmp(out, "\x11\x22\x33\x44\x55\x66\x77", 7)); n++;
    index_word = 0;
    assert(qcom_rng_read(&rng, out, 4) == 4); n++;
    words[0] = 0; index_word = 0;
    assert(qcom_rng_read(&rng, out, 4) == -EINVAL); n++;
    poll_error = -ETIMEDOUT;
    assert(qcom_rng_read(&rng, out, 4) == -ETIMEDOUT); n++;
    poll_error = 0; words[0] = 0x12345678; index_word = 0;
    assert(qcom_rng_generate(&tfm, NULL, 0, out, 4) == 0);
    assert(!rng.lock.held && !clock_on); n++;
    clock_error = -EIO;
    assert(qcom_rng_generate(&tfm, NULL, 0, out, 4) == -EIO); n++;
    assert(qcom_rng_enable(&rng) == -EIO); n++;
    clock_error = 0; registers[0x104 / 4] = 0; writes = 0;
    assert(qcom_rng_enable(&rng) == 0 && writes == 2 && !clock_on);
    assert((registers[0x100 / 4] & 0xffff) == 0xdddd); n++;
    assert(qcom_rng_enable(&rng) == 0 && writes == 2 && !clock_on); n++;
    assert(qcom_rng_seed(&tfm, NULL, 0) == 0); n++;
    printf("qcom_rng: %d host scenarios passed\n", n);
    return 0;
}
