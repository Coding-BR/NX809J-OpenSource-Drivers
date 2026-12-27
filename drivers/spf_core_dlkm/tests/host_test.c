#include <assert.h>
#include <stdbool.h>
#include <errno.h>
#include <stdio.h>
struct clk { int count, error; };
struct device { int unused; };
static int hw_vote_lock;
static bool is_init_done;
static void mutex_lock(int *lock) { (void)lock; }
static void mutex_unlock(int *lock) { (void)lock; }
static int clk_prepare_enable(struct clk *c) { if (c->error) return c->error; c->count++; return 0; }
static void clk_disable_unprepare(struct clk *c) { assert(c->count > 0); c->count--; }
static bool __clk_is_enabled(struct clk *c) { return c->count > 0; }
#define pr_err_ratelimited(...) ((void)0)
#define pr_debug(...) ((void)0)
#define dev_dbg(...) ((void)0)
#include "functions.inc"
int main(void)
{
    struct clk c = {0};
    assert(digital_cdc_rsc_mgr_hw_vote_enable(&c, NULL) == -EINVAL);
    is_init_done = true;
    assert(digital_cdc_rsc_mgr_hw_vote_enable(NULL, NULL) == -EINVAL);
    assert(digital_cdc_rsc_mgr_hw_vote_enable(&c, NULL) == 0 && c.count == 1);
    digital_cdc_rsc_mgr_hw_vote_reset(&c);
    assert(c.count == 1);
    digital_cdc_rsc_mgr_hw_vote_disable(&c, NULL);
    assert(c.count == 0);
    c.error = -EIO;
    assert(digital_cdc_rsc_mgr_hw_vote_enable(&c, NULL) == -EIO && c.count == 0);
    puts("PASS: 6 simulated CDC clock vote checks");
}
