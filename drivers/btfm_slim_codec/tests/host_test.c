/* SPDX-License-Identifier: GPL-2.0-only */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include "function.inc"
int main(void) {
    for (unsigned int i = 0; i <= UINT8_MAX; i++) {
        int expected = i == SLAVE_SB_PGD_PORT_TX1_FM || i == SLAVE_SB_PGD_PORT_TX2_FM ||
            i == CHRKVER3_SB_PGD_PORT_TX1_FM || i == CHRKVER3_SB_PGD_PORT_TX2_FM;
        assert(is_fm_port((uint8_t)i) == expected);
    }
    puts("PASS: 256 simulated SLIM port classification checks");
    return 0;
}
