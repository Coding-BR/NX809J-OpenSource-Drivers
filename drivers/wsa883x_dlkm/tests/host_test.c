#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include "functions.inc"
int main(void) {
    const struct { int reg; bool readable; } cases[] = {
        {0x46,true}, {0x47,false}, {0x4a,true}, {0x4b,false},
        {0x50,true}, {0x55,true}, {0x56,false}, {0xd0,true},
        {0xd1,false}, {0x105,true}, {0x106,false}, {0x2009,true}
    };
    for (unsigned int i=0; i<sizeof(cases)/sizeof(cases[0]); i++)
        assert(is_swr_slave_reg_readable(cases[i].reg) == cases[i].readable);
    puts("PASS: 12 simulated SoundWire register boundary checks");
    return 0;
}
