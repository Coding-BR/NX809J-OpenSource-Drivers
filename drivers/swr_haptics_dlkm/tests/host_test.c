#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
struct device { int unused; };
#include "constants.inc"
#include "functions.inc"
int main(void)
{
    const struct { unsigned int reg; bool vol, read, write; } cases[] = {
        {0x3000, false, false, false}, {0x3001, false, true, true},
        {FIFO_WR_READY_REG, false, true, false}, {NUM_PAT_SMPL_REG, false, true, false},
        {SWR_READ_DATA_REG, true, true, false}, {SWR_PLAY_REG, true, true, true},
        {SWR_VMAX_REG, true, true, true}
    };
    for (unsigned int i = 0; i < sizeof(cases)/sizeof(cases[0]); i++) {
        assert(swr_hap_volatile_register(NULL, cases[i].reg) == cases[i].vol);
        assert(swr_hap_readable_register(NULL, cases[i].reg) == cases[i].read);
        assert(swr_hap_writeable_register(NULL, cases[i].reg) == cases[i].write);
    }
    puts("PASS: 7 simulated SoundWire haptics register checks");
}
