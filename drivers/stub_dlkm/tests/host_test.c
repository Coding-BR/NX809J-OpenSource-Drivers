#include <assert.h>
#include <stdio.h>
#include <stddef.h>
struct device { int unused; };
struct platform_device { struct device dev; };
struct snd_soc_component_driver { int unused; };
struct snd_soc_dai_driver { int unused; };
static const struct snd_soc_component_driver soc_msm_stub = {0};
static struct snd_soc_dai_driver msm_stub_dais[2];
static struct platform_device device;
static int result, calls;
static int snd_soc_register_component(struct device *dev,
    const struct snd_soc_component_driver *component,
    struct snd_soc_dai_driver *dais, size_t count) {
    assert(dev == &device.dev && component == &soc_msm_stub);
    assert(dais == msm_stub_dais && count == 2);
    calls++; return result;
}
#define ARRAY_SIZE(a) (sizeof(a)/sizeof((a)[0]))
#define dev_dbg(...) ((void)0)
#include "functions.inc"
int main(void) {
    result=0; assert(msm_stub_dev_probe(&device)==0);
    result=-5; assert(msm_stub_dev_probe(&device)==-5);
    assert(calls==2);
    puts("PASS: 2 simulated MSM stub registration checks");
    return 0;
}
