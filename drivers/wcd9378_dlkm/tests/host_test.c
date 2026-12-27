#include <assert.h>
#include <stdio.h>
#include "constants.inc"
#define pr_debug(...) ((void)0)
#include "functions.inc"
int main(void) {
    const struct { int mode, rate; } cases[] = {
        {ADC_MODE_LP, 4800000}, {ADC_MODE_NORMAL, 9600000},
        {ADC_MODE_HIFI, 9600000}, {ADC_MODE_INVALID, 9600000},
        {-1, 9600000}, {99, 9600000}
    };
    for (unsigned int i=0; i<sizeof(cases)/sizeof(cases[0]); i++)
        assert(wcd9378_get_clk_rate(cases[i].mode) == cases[i].rate);
    puts("PASS: 6 simulated WCD9378 clock mode checks");
    return 0;
}
