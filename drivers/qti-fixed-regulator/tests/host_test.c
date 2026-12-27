#include <assert.h>
#include <errno.h>
#include <stdio.h>
struct device { int state; };
struct fixed_voltage_data { void *enable_clock; unsigned int enable_counter; int performance_state; };
struct regulator_dev { void *data; struct { struct device *parent; } dev; };
static int clock_result, domain_result, clock_calls;
static void *rdev_get_drvdata(struct regulator_dev *r) { return r->data; }
static int clk_prepare_enable(void *clock) { assert(clock); ++clock_calls; return clock_result; }
static void clk_disable_unprepare(void *clock) { assert(clock); ++clock_calls; }
static int dev_pm_genpd_set_performance_state(struct device *dev, int state)
{ if (!domain_result) dev->state = state; return domain_result; }
#include "functions.inc"
int main(void)
{
    struct device parent = {0};
    struct fixed_voltage_data data = {&parent, 0, 3};
    struct regulator_dev r = {&data, {&parent}};
    assert(reg_is_enabled(&r) == 0);
    clock_result = -EIO;
    assert(reg_clock_enable(&r) == -EIO && data.enable_counter == 0);
    clock_result = 0;
    assert(reg_clock_enable(&r) == 0 && data.enable_counter == 1);
    assert(reg_is_enabled(&r) == 1);
    assert(reg_clock_disable(&r) == 0 && data.enable_counter == 0);
    domain_result = -EIO;
    assert(reg_domain_enable(&r) == -EIO && data.enable_counter == 0);
    domain_result = 0;
    assert(reg_domain_enable(&r) == 0 && parent.state == 3);
    domain_result = -EIO;
    assert(reg_domain_disable(&r) == -EIO && data.enable_counter == 1);
    domain_result = 0;
    assert(reg_domain_disable(&r) == 0 && parent.state == 0);
    assert(data.enable_counter == 0 && clock_calls == 3);
    puts("PASS: 10 simulated fixed regulator checks");
}
