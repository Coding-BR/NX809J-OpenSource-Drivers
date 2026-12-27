#include <assert.h>
#include <stdio.h>
struct snd_kcontrol { int unused; };
struct snd_ctl_elem_info { int type; unsigned count; };
#define SNDRV_CTL_ELEM_TYPE_INTEGER 2
#include "functions.inc"
int main(void) {
    struct snd_kcontrol control={0}; struct snd_ctl_elem_info info={0};
    assert(msm_ext_disp_device_ctl_info(&control,&info)==0);
    assert(info.type==SNDRV_CTL_ELEM_TYPE_INTEGER && info.count==2);
    puts("PASS: 2 simulated HDMI control metadata checks");
    return 0;
}
