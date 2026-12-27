#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
enum wcd_cal_type { WCD9XXX_MIN_CAL, WCD9XXX_ANC_CAL = WCD9XXX_MIN_CAL,
    WCD9XXX_MAD_CAL, WCD9XXX_MBHC_CAL, WCD9XXX_VBAT_CAL, WCD9XXX_MAX_CAL };
enum { WCDCAL_RECIEVED = 2 };
struct firmware_cal { int value; };
struct fw_info { struct firmware_cal *fw[WCD9XXX_MAX_CAL]; unsigned long wcdcal_state[WCD9XXX_MAX_CAL]; int lock; };
static void mutex_lock(int *p) { (void)p; }
static void mutex_unlock(int *p) { (void)p; }
static bool test_bit(int n, const unsigned long *p) { return (*p & (1UL << n)) != 0; }
#define pr_err(...) ((void)0)
#include "functions.inc"
int main(void)
{
    struct firmware_cal cal = {42};
    struct fw_info fw = {0};
    assert(wcdcal_get_fw_cal(NULL, WCD9XXX_ANC_CAL) == NULL);
    assert(wcdcal_get_fw_cal(&fw, WCD9XXX_MAX_CAL) == NULL);
    assert(wcdcal_get_fw_cal(&fw, (enum wcd_cal_type)-1) == NULL);
    assert(wcdcal_get_fw_cal(&fw, WCD9XXX_MBHC_CAL) == NULL);
    fw.fw[WCD9XXX_MBHC_CAL] = &cal;
    fw.wcdcal_state[WCD9XXX_MBHC_CAL] = 1UL << WCDCAL_RECIEVED;
    assert(wcdcal_get_fw_cal(&fw, WCD9XXX_MBHC_CAL) == &cal);
    puts("PASS: 5 simulated WCD calibration lookup checks");
}
