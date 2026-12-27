#include <assert.h>
#include <errno.h>
#include <limits.h>
#include <stdbool.h>
#include <stdio.h>
struct freq_qos_request { bool active; unsigned int freq; };
struct cpufreq_cdev_device {
    unsigned long cur_state, max_state;
    unsigned int *freq_table;
    struct freq_qos_request qos_max_freq_req;
};
struct thermal_cooling_device { void *devdata; const char *type; };
static int update_result, updates;
static bool freq_qos_request_active(struct freq_qos_request *r) { return r->active; }
static int freq_qos_update_request(struct freq_qos_request *r, unsigned int f)
{ ++updates; if (update_result >= 0) r->freq = f; return update_result; }
#define pr_debug(...) ((void)0)
#define pr_err(...) ((void)0)
#include "functions.inc"
int main(void)
{
    unsigned int table[] = {3000, 2000, 1000};
    struct cpufreq_cdev_device hot = {.max_state = 2, .freq_table = table};
    struct thermal_cooling_device cdev = {&hot, "test"};
    unsigned long state = 99;
    assert(state_to_cpufreq(&hot, 1) == 2000);
    hot.freq_table = NULL;
    assert(state_to_cpufreq(&hot, 0) == UINT_MAX);
    hot.freq_table = table;
    assert(cpufreq_cdev_get_max_state(&cdev, &state) == 0 && state == 2);
    assert(cpufreq_cdev_get_state(&cdev, &state) == 0 && state == 0);
    assert(cpufreq_cdev_set_state(&cdev, 3) == -EINVAL && updates == 0);
    assert(cpufreq_cdev_set_state(&cdev, 0) == 0 && updates == 0);
    assert(cpufreq_cdev_set_state(&cdev, 1) == 0 && hot.cur_state == 1);
    hot.qos_max_freq_req.active = true;
    update_result = -EIO;
    assert(cpufreq_cdev_set_state(&cdev, 2) == -EIO && hot.cur_state == 1);
    update_result = 0;
    assert(cpufreq_cdev_set_state(&cdev, 2) == 0 && hot.cur_state == 2);
    assert(updates == 2 && hot.qos_max_freq_req.freq == 1000);
    assert(cpufreq_cdev_get_state(&cdev, &state) == 0 && state == 2);
    assert(cpufreq_cdev_set_state(&cdev, 0) == 0 && hot.qos_max_freq_req.freq == 3000);
    puts("PASS: 12 simulated CPU frequency cooling checks");
}
