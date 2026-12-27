#include <assert.h>
#include <stdbool.h>
#include <errno.h>
#include <stdio.h>
#define CPU_HOTPLUG_LEVEL 1
struct work_struct { int unused; };
struct cpu_hot_cdev { int cpu_id; bool cpu_hot_state; struct work_struct exec_work; };
struct thermal_cooling_device { void *devdata; };
static int cpu_hot_lock, system_highpri_wq, queued;
static struct work_struct *last_work;
static void mutex_lock(int *lock) { assert(!*lock); *lock = 1; }
static void mutex_unlock(int *lock) { assert(*lock); *lock = 0; }
static void queue_work(int queue, struct work_struct *work)
{ (void)queue; ++queued; last_work = work; }
#include "functions.inc"
int main(void)
{
    struct cpu_hot_cdev hot = {.cpu_id = 2};
    struct thermal_cooling_device cdev = {&hot};
    unsigned long state = 99;
    assert(cpu_hot_get_max_state(&cdev, &state) == 0 && state == 1);
    assert(cpu_hot_get_cur_state(&cdev, &state) == 0 && state == 0);
    hot.cpu_id = -1;
    assert(cpu_hot_set_cur_state(&cdev, 1) == -ENODEV && queued == 0);
    hot.cpu_id = 2;
    assert(cpu_hot_set_cur_state(&cdev, 2) == -EINVAL && queued == 0);
    assert(cpu_hot_set_cur_state(&cdev, 0) == 0 && queued == 0);
    assert(cpu_hot_set_cur_state(&cdev, 1) == 0 && hot.cpu_hot_state);
    assert(queued == 1 && last_work == &hot.exec_work);
    assert(cpu_hot_get_cur_state(&cdev, &state) == 0 && state == 1);
    assert(cpu_hot_set_cur_state(&cdev, 1) == 0 && queued == 1);
    assert(cpu_hot_set_cur_state(&cdev, 0) == 0 && !hot.cpu_hot_state && queued == 2);
    puts("PASS: 10 simulated CPU hotplug cooling checks");
}
