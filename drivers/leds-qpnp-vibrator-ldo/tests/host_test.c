#include <stdint.h>
#include <errno.h>
#include <stdbool.h>
#include <assert.h>
#include <stdio.h>
typedef uint32_t u32;
typedef uint8_t u8;
struct vib_ldo_chip { void *regmap; unsigned base; int ldo_uV; bool vib_enabled; };
#define roundup(x,y) ((((x)+(y)-1)/(y))*(y))
#define pr_err(...) ((void)0)
static int write_result, poll_result, writes;
static u8 written[2];
static int regmap_bulk_write(void *map, unsigned reg, const u8 *data, size_t len)
{ assert(map && len == 2); (void)reg; ++writes; written[0]=data[0]; written[1]=data[1]; return write_result; }
static int qpnp_vib_ldo_poll_status(struct vib_ldo_chip *chip) { assert(chip); return poll_result; }
#include "constants.inc"
#include "functions.inc"
int main(void) {
    struct vib_ldo_chip c = {&c, 0, 0, false};
    assert(!qpnp_vib_ldo_set_voltage(&c, 1800000) && c.ldo_uV == 1800000 && writes == 1);
    assert((written[0] | (written[1]<<8)) == 1800);
    assert(!qpnp_vib_ldo_set_voltage(&c, 1800000) && writes == 1);
    write_result = -EIO; assert(qpnp_vib_ldo_set_voltage(&c, 1900000) == -EIO && c.ldo_uV == 1800000);
    write_result = 0; c.vib_enabled = true; poll_result = -ETIMEDOUT;
    assert(qpnp_vib_ldo_set_voltage(&c, 1900000) == -ETIMEDOUT && c.ldo_uV == 1800000);
    poll_result = 0; assert(!qpnp_vib_ldo_set_voltage(&c,1900000) && c.ldo_uV == 1900000);
    puts("PASS: 6 simulated vibrator voltage checks");
}
