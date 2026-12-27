#include <assert.h>
#include <stdio.h>
enum { SND_JACK_BTN_0 = 0x4000, SND_JACK_BTN_1 = 0x2000,
       SND_JACK_BTN_2 = 0x1000, SND_JACK_BTN_3 = 0x0800,
       SND_JACK_BTN_4 = 0x0400, SND_JACK_BTN_5 = 0x0200 };
struct callbacks { int (*map_btn_code_to_num)(void *); };
struct wcd_mbhc { struct callbacks *mbhc_cb; void *component; };
static int map_button(void *component) { return *(int *)component; }
#include "functions.inc"
int main(void)
{
    int code = 0;
    struct callbacks cb = {map_button};
    struct wcd_mbhc m = {&cb, &code};
    const int expected[] = {0x4000, 0x2000, 0x1000, 0x0800, 0x0400, 0x0200};
    for (code = 0; code < 6; code++)
        assert(wcd_mbhc_get_button_mask(&m) == expected[code]);
    code = -1; assert(wcd_mbhc_get_button_mask(&m) == 0);
    code = 6; assert(wcd_mbhc_get_button_mask(&m) == 0);
    puts("PASS: 8 simulated MBHC button mask checks");
}
