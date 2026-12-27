#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint16_t u16;
#include "constants.inc"
#include "functions.inc"
int main(void) {
    const struct { u16 reg, primary, index; } cases[] = {
        {LPASS_CDC_WSA2_RX0_RX_PATH_CTL,LPASS_CDC_WSA2_RX0_RX_PATH_CTL,0},
        {LPASS_CDC_WSA2_RX0_RX_PATH_MIX_CTL,LPASS_CDC_WSA2_RX0_RX_PATH_CTL,0},
        {LPASS_CDC_WSA2_RX1_RX_PATH_CTL,LPASS_CDC_WSA2_RX1_RX_PATH_CTL,1},
        {LPASS_CDC_WSA2_RX1_RX_PATH_MIX_CTL,LPASS_CDC_WSA2_RX1_RX_PATH_CTL,1}
    };
    for (unsigned int i=0;i<sizeof(cases)/sizeof(cases[0]);i++) {
        u16 index=99; assert(lpass_cdc_wsa2_macro_interp_get_primary_reg(cases[i].reg,&index)==cases[i].primary);
        assert(index==cases[i].index);
    }
    u16 index=99; assert(lpass_cdc_wsa2_macro_interp_get_primary_reg(0,&index)==0 && index==99);
    puts("PASS: 5 simulated LPASS interpolator register checks"); return 0;
}
