#include <assert.h>
#include <stdio.h>
#include "constants.inc"
#include "functions.inc"
int main(void) {
    const struct { int mode, rate; } cases[] = {
        {ADC_MODE_ULP2, 600000}, {ADC_MODE_ULP1, 1200000},
        {ADC_MODE_LP, 4800000}, {ADC_MODE_NORMAL, 9600000},
        {ADC_MODE_LO_HIF, 9600000}, {ADC_MODE_HIFI, 9600000},
        {ADC_MODE_INVALID, 9600000}, {-1, 9600000}
    };
    for (unsigned int i=0; i<sizeof(cases)/sizeof(cases[0]); i++)
        assert(wcd939x_get_clk_rate(cases[i].mode) == cases[i].rate);
    puts("PASS: 8 simulated WCD939x clock mode checks");
    return 0;
}
