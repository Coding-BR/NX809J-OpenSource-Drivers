#include <assert.h>
#include <errno.h>
#include <stdio.h>
#define BOOT_CMD 1
#define IMAGE_UNLOAD_CMD 0
#define pr_err(...) ((void)0)
#define pr_debug(...) ((void)0)
struct kobject { int unused; };
struct kobj_attribute { int unused; };
struct platform_device { int unused; };
static struct platform_device device, *adsp_private = &device;
static int boots, unloads;
static void adsp_loader_do(struct platform_device *p) { assert(p == &device); boots++; }
static void adsp_loader_unload(struct platform_device *p) { assert(p == &device); unloads++; }
#include "functions.inc"
int main(void) {
    assert(adsp_boot_store(NULL, NULL, "bad", 3) == -EINVAL);
    assert(adsp_boot_store(NULL, NULL, "1", 1) == 1 && boots == 1);
    assert(adsp_boot_store(NULL, NULL, "0", 1) == 1 && unloads == 1);
    assert(adsp_boot_store(NULL, NULL, "7", 1) == 1 && boots == 1 && unloads == 1);
    puts("PASS: 4 simulated ADSP loader control checks");
    return 0;
}
