#include <stdint.h>
#include <limits.h>
#include <errno.h>
#include <assert.h>
#include <stdio.h>
typedef uint32_t u32;
struct device { void *of_node; };
struct platform_device { struct device dev; };
static int result;
static u32 property;
static int of_property_read_u32(void *node, const char *name, u32 *value)
{ assert(node && name); if (!result) *value = property; return result; }
#define dev_err(...) ((void)0)
#include "functions.inc"
int main(void) {
    struct platform_device p = {{&p}};
    u32 value = 0;
    result = -EINVAL; assert(!ramoops_parse_dt_u32(&p,"size",42,&value) && value == 42);
    result = -EIO; assert(ramoops_parse_dt_u32(&p,"size",42,&value) == -EIO);
    result = 0; property = INT_MAX; assert(!ramoops_parse_dt_u32(&p,"size",42,&value) && value == INT_MAX);
    property = (u32)INT_MAX + 1; assert(ramoops_parse_dt_u32(&p,"size",42,&value) == -EOVERFLOW);
    property = 0; assert(!ramoops_parse_dt_u32(&p,"size",42,&value) && !value);
    puts("PASS: 5 simulated ramoops property checks");
}
