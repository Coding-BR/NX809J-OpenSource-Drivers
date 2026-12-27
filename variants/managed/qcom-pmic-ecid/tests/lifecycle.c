#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef uint8_t u8;
typedef uint32_t u32;
typedef uint64_t u64;
#define MAX_CHAR_SIZE 32
#define MAX_REGS 12
#define PMIC_ECID_OFFSET 0xf3
#define GFP_KERNEL 0
#define __init
#define MKDEV(a, b) (b)
#define IS_ERR(p) ((uintptr_t)(p) >= (uintptr_t)-4095)
#define PTR_ERR(p) ((int)(intptr_t)(p))
#define cpu_to_be64(x) ((unsigned long long)__builtin_bswap64(x))
#define cpu_to_be32(x) __builtin_bswap32(x)
#define scnprintf snprintf

struct device { struct device *parent; void *of_node; };
struct platform_device { struct device dev; void *data; };
struct regmap { int unused; };
struct pmic_ecid { struct device *dev; char ecid_str[MAX_CHAR_SIZE]; int index; };
static int pmic_ecid_dev_ida, pmic_ecid_class, pmic_ecid_driver;
static struct pmic_ecid allocation;
static struct device published, parent;
static struct regmap map;
static int failure, ids, publications, unregistrations, class_registered;
enum { OK, ALLOC, REGMAP, REG, NAME, READ, IDA, CREATE, CLASS, DRIVER };

static void *devm_kzalloc(struct device *d, size_t n, int f)
{
    memset(&allocation, 0, sizeof(allocation));
    return failure == ALLOC ? NULL : &allocation;
}
static struct regmap *dev_get_regmap(struct device *d, const char *n)
{ return failure == REGMAP ? NULL : &map; }
static int dev_err_probe(struct device *d, int rc, const char *fmt, ...) { return rc; }
static int of_property_read_u32(void *n, const char *s, u32 *v)
{ *v = 0x100; return failure == REG ? -EINVAL : 0; }
static int of_property_present(void *n, const char *s) { return 1; }
static int of_property_read_string(void *n, const char *s, const char **v)
{ *v = "pmic"; return failure == NAME ? -EINVAL : 0; }
static const char *dev_name(struct device *d) { return "parent"; }
static int regmap_bulk_read(struct regmap *r, unsigned int a, void *p, size_t n)
{
    assert(a == 0x1f3 && n == MAX_REGS && publications == 0);
    if (failure == READ) return -EIO;
    for (size_t i = 0; i < n; i++) ((u8 *)p)[i] = i;
    return 0;
}
static int ida_alloc(int *ida, int flags)
{ if (failure == IDA) return -ENOMEM; ids++; return 7; }
static void ida_free(int *ida, int index)
{ assert(index == 7 && ids == 1); ids--; }
static struct device *device_create(int *cls, struct device *p, int index,
                                    void *data, const char *fmt, ...)
{
    assert(index == 7 && strcmp(((struct pmic_ecid *)data)->ecid_str,
                               "0x000102030405060708090a0b") == 0);
    if (failure == CREATE) return (struct device *)(intptr_t)-EEXIST;
    publications++;
    return &published;
}
static void device_unregister(struct device *d)
{ assert(d == &published && publications == 1); publications--; unregistrations++; }
static void platform_set_drvdata(struct platform_device *p, void *v) { p->data = v; }
static void *platform_get_drvdata(struct platform_device *p) { return p->data; }
static int class_register(int *c)
{ if (failure == CLASS) return -EINVAL; class_registered++; return 0; }
static void class_unregister(int *c) { assert(class_registered == 1); class_registered--; }
static int platform_driver_register(int *d) { return failure == DRIVER ? -EIO : 0; }
#define pr_err(...) ((void)0)

#include "functions.inc"

int main(void)
{
    struct platform_device p = { .dev = { .parent = &parent } };
    u8 unaligned[14] = {0,0,1,2,3,4,5,6,7,8,9,10,11,0};
    struct pmic_ecid formatted = {0};
    assert(store_ecid_info(NULL, unaligned + 1) == -EINVAL);
    assert(store_ecid_info(&formatted, unaligned + 1) == 26);
    assert(!strcmp(formatted.ecid_str, "0x000102030405060708090a0b"));
    for (failure = ALLOC; failure <= CREATE; failure++) {
        assert(pmic_ecid_probe(&p) < 0);
        assert(ids == 0 && publications == 0 && p.data == NULL);
    }
    failure = OK;
    assert(pmic_ecid_probe(&p) == 0);
    assert(ids == 1 && publications == 1);
    pmic_ecid_remove(&p);
    assert(ids == 0 && publications == 0 && unregistrations == 1);
    failure = CLASS;
    assert(qcom_pmic_ecid_init() == -EINVAL && class_registered == 0);
    failure = DRIVER;
    assert(qcom_pmic_ecid_init() == -EIO && class_registered == 0);
    failure = OK;
    assert(qcom_pmic_ecid_init() == 0 && class_registered == 1);
    class_unregister(&pmic_ecid_class);
    puts("PASS: formatting, 7 probe failures, probe/remove and 3 init paths");
    return 0;
}
