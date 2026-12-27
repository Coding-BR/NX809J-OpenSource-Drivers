#include <assert.h>
#include <errno.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
typedef unsigned int u32;
struct device { struct device *parent; void *of_node; };
struct regmap { int dummy; };
struct reboot_mode_driver { struct device *dev; int (*write)(struct reboot_mode_driver *, unsigned int); };
struct platform_device { struct device dev; void *data; };
struct pm8916_pon {
    struct device *dev;
    struct regmap *regmap;
    u32 baseaddr;
    struct reboot_mode_driver reboot_mode;
    long reason_shift;
};
#define container_of(p,t,m) ((t *)((char *)(p)-offsetof(t,m)))
#define GENMASK(h,l) (((~0U) << (l)) & (~0U >> (31-(h))))
#define PON_SOFT_RB_SPARE 0x8f
#define NO_REASON_SHIFT 0
#define GFP_KERNEL 0
#define dev_err(...) ((void)0)
static struct pm8916_pon storage;
static struct regmap map;
static int alloc_fail, map_fail, read_error, register_error, populate_error, write_error;
static int shift, registrations, populations, writes;
static unsigned int reg_addr, reg_mask, reg_value;
static void *devm_kzalloc(struct device *dev, size_t size, int flags) {
    (void)dev; (void)size; (void)flags;
    memset(&storage, 0, sizeof(storage));
    return alloc_fail ? NULL : &storage;
}
static struct regmap *dev_get_regmap(struct device *dev, const char *name) {
    (void)dev; (void)name; return map_fail ? NULL : &map;
}
static int of_property_read_u32(void *node, const char *name, u32 *out) {
    (void)node; (void)name; *out = 0x800; return read_error;
}
static void *of_device_get_match_data(struct device *dev) {
    (void)dev; return (void *)(long)shift;
}
static int devm_reboot_mode_register(struct device *dev, struct reboot_mode_driver *mode) {
    (void)dev; assert(mode->write); registrations++; return register_error;
}
static void platform_set_drvdata(struct platform_device *dev, void *data) { dev->data = data; }
static int devm_of_platform_populate(struct device *dev) { (void)dev; populations++; return populate_error; }
static int regmap_update_bits(struct regmap *r, unsigned int addr, unsigned int mask, unsigned int value) {
    (void)r; writes++; reg_addr=addr; reg_mask=mask; reg_value=value; return write_error;
}
#include "functions.inc"
int main(void) {
    struct platform_device p = {0};
    alloc_fail=1; assert(pm8916_pon_probe(&p)==-ENOMEM); alloc_fail=0;
    map_fail=1; assert(pm8916_pon_probe(&p)==-ENODEV); map_fail=0;
    read_error=-EINVAL; assert(pm8916_pon_probe(&p)==-EINVAL); read_error=0;
    shift=1; register_error=-EIO;
    assert(pm8916_pon_probe(&p)==-EIO && registrations==1 && populations==0);
    register_error=0; shift=0;
    assert(pm8916_pon_probe(&p)==0 && registrations==1 && populations==1 && p.data==&storage);
    shift=1; assert(pm8916_pon_probe(&p)==0 && registrations==2);
    assert(storage.reboot_mode.write(&storage.reboot_mode, 3)==0);
    assert(writes==1 && reg_addr==0x88f && reg_mask==0xfe && reg_value==6);
    shift=2; assert(pm8916_pon_probe(&p)==0 && registrations==3);
    write_error=-EIO; assert(pm8916_reboot_mode_write(&storage.reboot_mode, 3)==-EIO);
    assert(reg_mask==0xfc && reg_value==12);
    populate_error=-ENOMEM; assert(pm8916_pon_probe(&p)==-ENOMEM);
    puts("PASS: 10 simulated Qualcomm PON checks");
    return 0;
}
