#include <assert.h>
#include <stdio.h>
#define POOL_LEN 4
#define ERR_GET_ORDER_ERR 1
static int static_pool_size[POOL_LEN], target_pool_size[POOL_LEN];
static unsigned long long rmnet_mem_err[2];
#include "functions.inc"
int main(void) {
    target_pool_size[0]=10; target_pool_size[1]=20;
    static_pool_size[1]=12; static_pool_size[3]=8;
    assert(rmnet_mem_get_pool_size(0)==10);
    assert(rmnet_mem_get_pool_size(1)==12);
    assert(rmnet_mem_get_pool_size(2)==0);
    assert(rmnet_mem_get_pool_size(3)==8);
    assert(rmnet_mem_get_pool_size(4)==0);
    assert(rmnet_mem_get_pool_size(100)==0);
    assert(rmnet_mem_err[ERR_GET_ORDER_ERR]==2);
    puts("PASS: 7 simulated RMNET memory pool checks");
    return 0;
}
