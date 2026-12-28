// SPDX-License-Identifier: GPL-2.0-only
// Host-only test of the extracted shutdown retry function.
#include <errno.h>
#include <stdio.h>
struct qcom_adsp { int pas_id; };
#define ADSP_DECRYPT_SHUTDOWN_DELAY_MS 100
static int scenario, calls, sleeps, bad_args;
static void msleep(unsigned int delay)
{
    sleeps++;
    if (delay != ADSP_DECRYPT_SHUTDOWN_DELAY_MS) bad_args++;
}
static int qcom_scm_pas_shutdown(unsigned int id)
{
    if (id != 7) bad_args++;
    calls++;
    if (scenario == 1 && calls < 3) return -EINVAL;
    if (scenario == 2) return -EINVAL;
    if (scenario == 3) return -EIO;
    return 0;
}
#include "shutdown_impl.h"
int main(void)
{
    struct qcom_adsp adsp = { .pas_id = 7 };
    const int expected_ret[] = { 0, 0, -EINVAL, -EIO };
    const int expected_calls[] = { 1, 3, 50, 1 };
    for (scenario = 0; scenario < 4; scenario++) {
        calls = sleeps = bad_args = 0;
        int ret = adsp_shutdown_poll_decrypt(&adsp);
        if (ret != expected_ret[scenario] || calls != expected_calls[scenario] ||
            sleeps != calls || bad_args) return 1;
    }
    puts("PASS: 8 simulated Q6V5 PAS shutdown checks");
    return 0;
}
