#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint32_t u32;
#define LPI_GPIO_DRV_2_MA 2
#define LPI_GPIO_DRV_16_MA 16
#include "functions.inc"
int main(void) {
    for (u32 i=0; i<=20; ++i) {
        u32 clamped=i<2 ? 2 : i>16 ? 16 : i;
        assert(lpi_drive_to_regval(i)==clamped/2-1);
    }
    for (u32 i=0; i<8; ++i) assert(lpi_regval_to_drive(i)==(i+1)*2);
    puts("PASS: 29 simulated LPI drive strength checks");
    return 0;
}
