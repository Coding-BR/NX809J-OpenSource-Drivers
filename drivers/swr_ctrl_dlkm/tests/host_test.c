#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t u8;
#include "functions.inc"
int main(void)
{
    const int clocks[][3] = {
        {100, 100, 0}, {100, 50, 1}, {100, 25, 2}, {100, 30, 0},
        {800, 100, 3}, {1600, 100, 4}, {3200, 100, 5}, {0, 100, 0}
    };
    for (unsigned int i = 0; i < sizeof(clocks)/sizeof(clocks[0]); i++)
        assert(swrm_get_clk_div(clocks[i][0], clocks[i][1]) == clocks[i][2]);
    puts("PASS: 8 simulated SoundWire clock divider checks");
}
