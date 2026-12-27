/* SPDX-License-Identifier: GPL-2.0 */
#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t u8;
typedef uint32_t u32;
#define BIT(n) (1U << (n))
struct device_node { int unused; };
struct device { struct device_node *of_node; };
struct regmap { int unused; };
struct regulator_bulk_data { const char *supply; };
struct phy { void *data; };
enum phy_mode { PHY_MODE_USB_HOST, PHY_MODE_USB_DEVICE, PHY_MODE_OTHER };
#include "definitions.inc"
static int enable_error, disable_error, poll_error, property_mask, writes, enabled, errors;
static u32 addresses[32], values[32];
static void *phy_get_drvdata(struct phy *p) { return p->data; }
static int of_property_read_u8(struct device_node *p, const char *key, u8 *v) {
    if (!property_mask) return -EINVAL;
    *v = 7; return 0;
}
static int regulator_bulk_enable(int n, struct regulator_bulk_data *r) {
    if (enable_error) return enable_error;
    enabled += n; return 0;
}
static int regulator_bulk_disable(int n, struct regulator_bulk_data *r) {
    if (disable_error) return disable_error;
    enabled -= n; return 0;
}
static int regmap_write(struct regmap *r, u32 address, u32 value) {
    assert(writes < 32); addresses[writes] = address; values[writes++] = value; return 0;
}
#define regmap_read_poll_timeout(r, addr, val, condition, delay, timeout) \
    ({ (val) = poll_error ? 0 : RPTR_OK; poll_error ? poll_error : ((condition) ? 0 : -ETIMEDOUT); })
#define dev_err(dev, ...) ((void)(dev), errors++)
#include "functions.inc"
int main(void) {
    struct device_node node = {0}; struct device dev = {&node}; struct regmap map = {0};
    u32 table[NUM_TUNE_FIELDS] = { [TUNE_IUSB2] = 8, [TUNE_USB2_PREEM] = 5 };
    struct eusb2_repeater_cfg cfg = {.init_tbl = table, .num_vregs = 2};
    struct regulator_bulk_data regulators[2] = {{0}};
    struct eusb2_repeater r = {.dev = &dev, .regmap = &map, .cfg = &cfg, .base = 0x100, .vregs = regulators};
    struct phy phy = {&r};
    enable_error = -EIO;
    assert(eusb2_repeater_init(&phy) == -EIO && writes == 0 && enabled == 0);
    enable_error = 0;
    assert(eusb2_repeater_init(&phy) == 0 && enabled == 2 && writes == 13);
    assert(addresses[0] == 0x100 + EUSB2_EN_CTL1 && values[0] == EUSB2_RPTR_EN);
    assert(addresses[11] == 0x100 + EUSB2_TUNE_HSDISC && values[11] == 0);
    assert(addresses[12] == 0x100 + EUSB2_TUNE_IUSB2 && values[12] == 8);
    writes = 0; property_mask = 1;
    assert(eusb2_repeater_init(&phy) == 0 && values[12] == 7 && values[10] == 7);
    writes = 0; poll_error = -ETIMEDOUT;
    assert(eusb2_repeater_init(&phy) == -ETIMEDOUT && errors == 1);
    writes = 0;
    assert(eusb2_repeater_set_mode(&phy, PHY_MODE_USB_HOST, 0) == 0 && writes == 2);
    assert(addresses[0] == 0x100 + EUSB2_FORCE_EN_5 && values[0] == F_CLK_19P2M_EN);
    writes = 0;
    assert(eusb2_repeater_set_mode(&phy, PHY_MODE_USB_DEVICE, 0) == 0 && writes == 2);
    assert(values[0] == 0 && values[1] == 0);
    writes = 0;
    assert(eusb2_repeater_set_mode(&phy, PHY_MODE_OTHER, 0) == -EINVAL && writes == 0);
    disable_error = -EIO;
    assert(eusb2_repeater_exit(&phy) == -EIO);
    disable_error = 0;
    assert(eusb2_repeater_exit(&phy) == 0);
    puts("PASS: 10 simulated eUSB2 repeater checks");
    return 0;
}
