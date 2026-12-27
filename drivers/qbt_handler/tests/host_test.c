#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
struct touch_event { int X,Y; };
struct qbt_touch_config_v3 { int left,top,right,bottom; };
#define qbt_info(...) ((void)0)
#include "functions.inc"
int main(void) {
    struct qbt_touch_config_v3 box={10,20,30,40};
    struct touch_event points[]={{10,20},{30,40},{20,30},{9,20},{30,41},{31,30}};
    bool expected[]={true,true,true,false,false,false};
    for (unsigned int i=0;i<sizeof(points)/sizeof(points[0]);i++)
        assert(qbt_touch_filter_aoi_region(&points[i],&box)==expected[i]);
    puts("PASS: 6 simulated QBT region boundary checks");
    return 0;
}
