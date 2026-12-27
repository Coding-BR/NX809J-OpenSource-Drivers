#include <assert.h>
#include <errno.h>
#include <stdio.h>
struct device { int unused; };
enum cnss_utils_cc_src { CC_TEST=1 };
struct cnss_utils_priv { int driver_load_cnt; enum cnss_utils_cc_src cc_source; };
static struct cnss_utils_priv *cnss_utils_priv;
#include "functions.inc"
int main(void) {
    struct cnss_utils_priv priv={0};
    assert(cnss_utils_get_driver_load_cnt(NULL)==-EINVAL);
    cnss_utils_increment_driver_load_cnt(NULL);
    cnss_utils_set_cc_source(NULL,CC_TEST);
    assert((int)cnss_utils_get_cc_source(NULL)==-EINVAL);
    cnss_utils_priv=&priv;
    cnss_utils_increment_driver_load_cnt(NULL);
    assert(cnss_utils_get_driver_load_cnt(NULL)==1);
    cnss_utils_set_cc_source(NULL,CC_TEST);
    assert(cnss_utils_get_cc_source(NULL)==CC_TEST);
    puts("PASS: 6 simulated CNSS utility state checks");
    return 0;
}
