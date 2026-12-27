#include <stdbool.h>
#include <assert.h>
#include <stdio.h>
#include <stddef.h>
#include <stdint.h>
typedef unsigned int u32;
typedef unsigned int __poll_t;
typedef struct { int unused; } poll_table;
struct file { int unused; };
struct rpmsg_endpoint { int unused; };
struct qcom_smd_channel { int fblockread_event; };
struct qcom_smd_endpoint { struct rpmsg_endpoint ept; struct qcom_smd_channel *qsch; };
static struct qcom_smd_endpoint *to_smd_endpoint(struct rpmsg_endpoint *e) {
    return (struct qcom_smd_endpoint *)((char *)e - offsetof(struct qcom_smd_endpoint,ept));
}
static int available, calls, should_wait, last_len, wait_calls;
static void *last_data;
static struct qcom_smd_channel *last_channel;
static int __qcom_smd_send(struct qcom_smd_channel *c, const void *data, int len, int wait) {
    calls++; last_channel=c; last_data=(void *)data; last_len=len; should_wait=wait; return -7;
}
static int qcom_smd_get_tx_avail(struct qcom_smd_channel *c) { (void)c; return available; }
static void poll_wait(struct file *f, int *event, poll_table *p) { (void)f; (void)event; (void)p; wait_calls++; }
#define EPOLLOUT 4U
#define EPOLLWRNORM 256U
#include "functions.inc"
int main(void) {
    struct qcom_smd_channel c={0};
    struct qcom_smd_endpoint e={.qsch=&c};
    char data[4]={0};
    assert(qcom_smd_send(&e.ept,data,4)==-7 && should_wait && last_channel==&c && last_data==data && last_len==4);
    assert(qcom_smd_trysend(&e.ept,data,3)==-7 && !should_wait && last_len==3);
    assert(qcom_smd_sendto(&e.ept,data,2,9)==-7 && should_wait && last_len==2);
    assert(qcom_smd_trysendto(&e.ept,data,1,9)==-7 && !should_wait && last_len==1 && calls==4);
    available=20; assert(qcom_smd_poll(&e.ept,NULL,NULL)==0 && wait_calls==1);
    available=21; assert(qcom_smd_poll(&e.ept,NULL,NULL)==(EPOLLOUT|EPOLLWRNORM) && wait_calls==2);
    puts("PASS: 6 simulated Qualcomm SMD checks");
    return 0;
}
