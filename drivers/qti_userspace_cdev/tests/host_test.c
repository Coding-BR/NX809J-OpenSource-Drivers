#include <assert.h>
#include <errno.h>
#include <stdio.h>
struct userspace_cdev { unsigned int cur_level, max_level; };
struct thermal_cooling_device { void *devdata; };
#include "functions.inc"
int main(void)
{
    struct userspace_cdev hot = {.max_level = 3};
    struct thermal_cooling_device cdev = {&hot}, bad = {NULL};
    unsigned long state = 99;
    assert(userspace_get_max_state(&bad, &state) == -EINVAL);
    assert(userspace_get_cur_state(&bad, &state) == -EINVAL);
    assert(userspace_set_cur_state(&bad, 0) == -EINVAL);
    assert(userspace_get_max_state(&cdev, &state) == 0 && state == 3);
    assert(userspace_get_cur_state(&cdev, &state) == 0 && state == 0);
    assert(userspace_set_cur_state(&cdev, 4) == -EINVAL && hot.cur_level == 0);
    assert(userspace_set_cur_state(&cdev, 3) == 0 && hot.cur_level == 3);
    assert(userspace_set_cur_state(&cdev, 3) == 0 && hot.cur_level == 3);
    assert(userspace_set_cur_state(&cdev, 0) == 0 && hot.cur_level == 0);
    puts("PASS: 9 simulated userspace cooling checks");
}
