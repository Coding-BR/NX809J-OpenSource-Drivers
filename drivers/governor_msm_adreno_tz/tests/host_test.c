/* SPDX-License-Identifier: GPL-2.0-only */
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef uint32_t u32;
typedef int64_t s64;
struct devfreq_msm_adreno_tz_data { bool is_64, ctxt_aware_enable; };
static int tz_lock, barriers, locked, called, saved_level, saved_context;
static s64 saved_total, saved_busy;
static void barrier(void) { barriers++; }
#define __iowmb() barrier()
static void spin_lock(int *lock) { assert(!*lock); *lock = 1; locked++; }
static void spin_unlock(int *lock) { assert(*lock); *lock = 0; locked--; }
static int qcom_scm_io_reset(void) { called = 1; assert(locked == 1); return 11; }
static int qcom_scm_dcvs_reset(void) { called = 2; return 12; }
static int qcom_scm_dcvs_update(int l, s64 t, s64 b) {
    called = 3; assert(locked == 1); saved_level=l; saved_total=t; saved_busy=b; return 13;
}
static int qcom_scm_dcvs_update_v2(int l, s64 t, s64 b) {
    called = 4; saved_level=l; saved_total=t; saved_busy=b; return 14;
}
static int qcom_scm_dcvs_update_ca_v2(int l, s64 t, s64 b, int c) {
    called = 5; saved_level=l; saved_total=t; saved_busy=b; saved_context=c; return 15;
}
#include "functions.inc"
int main(void) {
    struct devfreq_msm_adreno_tz_data p = {0};
    assert(__secure_tz_reset_entry2(NULL, 0, false) == 11 && called == 1 && !locked);
    assert(__secure_tz_reset_entry2(NULL, 0, true) == 12 && called == 2);
    assert(__secure_tz_update_entry3(2, 100, 60, 3, &p) == 13 && called == 3 && !locked);
    assert(saved_level == 2 && saved_total == 100 && saved_busy == 60);
    p.is_64 = true;
    assert(__secure_tz_update_entry3(1, 80, 40, 2, &p) == 14 && called == 4);
    p.ctxt_aware_enable = true;
    assert(__secure_tz_update_entry3(3, 90, 50, 4, &p) == 15 && called == 5 && saved_context == 4);
    assert(barriers == 5);
    puts("PASS: 5 simulated SCM dispatch checks");
    return 0;
}
