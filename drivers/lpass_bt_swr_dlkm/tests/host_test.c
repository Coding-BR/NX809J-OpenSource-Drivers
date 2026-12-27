#include <assert.h>
#include <stdbool.h>
#include <errno.h>
#include <stdio.h>
#ifndef ENOTSYNC
#define ENOTSYNC 159
#endif
struct lpass_bt_swr_priv {
    void *dev; int vote_lock; bool dev_up;
    void *lpass_core_hw_vote, *lpass_audio_hw_vote;
    int core_hw_vote_count, core_audio_vote_count;
};
static int gets, puts_count, busy;
static void mutex_lock(int *lock) { (void)lock; }
static void mutex_unlock(int *lock) { (void)lock; }
static void pm_runtime_get_sync(void *dev) { (void)dev; gets++; }
static void pm_runtime_put_autosuspend(void *dev) { (void)dev; puts_count++; }
static void pm_runtime_mark_last_busy(void *dev) { (void)dev; busy++; }
#define pr_err(...) ((void)0)
#define pr_err_ratelimited(...) ((void)0)
#include "functions.inc"
int main(void)
{
    int token = 1;
    struct lpass_bt_swr_priv p = {0};
    assert(lpass_bt_swr_core_vote(NULL, true) == -EINVAL);
    assert(lpass_bt_swr_core_vote(&p, true) == -EINVAL);
    p.dev_up = true;
    assert(lpass_bt_swr_core_vote(&p, true) == 0 && gets == 1);
    p.lpass_core_hw_vote = &token;
    assert(lpass_bt_swr_core_vote(&p, true) == -ENOTSYNC);
    p.core_hw_vote_count = 1; p.lpass_audio_hw_vote = &token;
    assert(lpass_bt_swr_core_vote(&p, true) == -ENOTSYNC);
    p.core_audio_vote_count = 1;
    assert(lpass_bt_swr_core_vote(&p, false) == 0 && puts_count == 1 && busy == 1);
    assert(lpass_bt_swr_check_core_votes(&p));
    puts("PASS: 6 simulated LPASS Bluetooth vote checks");
}
