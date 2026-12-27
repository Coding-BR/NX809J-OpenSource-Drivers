#include <assert.h>
#include <errno.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
struct cnss_pool { size_t size; int min; const char *name; void **pool_ptrs; int table_capacity; };
static struct cnss_pool pools[1], *cnss_pools = pools;
#define GFP_ATOMIC 0
#define pr_debug(...) ((void)0)
static void *krealloc(void *p, size_t n, int flags) { (void)flags; return realloc(p,n); }
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wsign-compare"
#include "functions.inc"
#pragma GCC diagnostic pop
int main(void) {
    int a, b, c;
    pools[0].size = 8192;
    pools[0].name = "test";
    pools[0].table_capacity = 2;
    pools[0].pool_ptrs = calloc(2,sizeof(void *));
    assert(pools[0].pool_ptrs);
    assert(cnss_pool_alloc_threshold() == 8192);
    assert(!wcnss_find_pool_table_slot(0,&a));
    assert(!wcnss_find_pool_table_slot(0,&b));
    assert(!wcnss_find_pool_table_slot(0,&c) && pools[0].table_capacity == 3);
    assert(wcnss_free_pool_table_slot(pools[0],&b) == 1 && !pools[0].pool_ptrs[1]);
    assert(wcnss_free_pool_table_slot(pools[0],&b) == -EPERM);
    assert(!wcnss_find_pool_table_slot(0,&b) && pools[0].pool_ptrs[1] == &b);
    free(pools[0].pool_ptrs);
    puts("PASS: 7 simulated CNSS pool table checks");
}
