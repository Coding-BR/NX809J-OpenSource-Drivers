#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stddef.h>
typedef uint8_t u8;
typedef void (*cld80211_cb)(const void *, int, void *);
#define CLD80211_MAX_COMMANDS 40
#define pr_debug(...) ((void)0)
struct cld_ops { cld80211_cb cb; void *cb_ctx; };
struct cld80211_nl_data { struct cld_ops cld_ops[CLD80211_MAX_COMMANDS]; };
static struct cld80211_nl_data data;
static struct cld80211_nl_data *get_local_ctx(void) { return &data; }
static void callback(const void *p, int n, void *ctx) { }
#include "functions.inc"
int main(void) {
    assert(register_cld_cmd_cb(0,callback,&data)==-EINVAL);
    assert(register_cld_cmd_cb(41,callback,&data)==-EINVAL);
    assert(register_cld_cmd_cb(1,callback,&data)==0);
    assert(data.cld_ops[0].cb==callback && data.cld_ops[0].cb_ctx==&data);
    assert(deregister_cld_cmd_cb(1)==0);
    assert(!data.cld_ops[0].cb && !data.cld_ops[0].cb_ctx);
    assert(deregister_cld_cmd_cb(0)==-EINVAL);
    puts("PASS: 6 simulated CNSS command registration checks");
    return 0;
}
