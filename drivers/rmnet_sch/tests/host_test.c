#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t u8;
#define RMNET_SCH_MAX_QUEUE 4
struct qdisc_skb_head { unsigned int qlen; };
struct rmnet_sch_queue {
    struct qdisc_skb_head q;
    int pkts_quota, bytes_quota;
    unsigned int qlen_thresh, qlen_thresh2;
};
struct rmnet_sch_priv { struct rmnet_sch_queue queue[RMNET_SCH_MAX_QUEUE]; };
#include "arrays.inc"
#include "functions.inc"
int main(void) {
    struct rmnet_sch_priv p={0};
    assert(rmnet_sch_next_to_drop(&p)==4);
    rmnet_sch_set_qlen(&p,0,100);
    rmnet_sch_set_qlen(&p,1,100);
    assert(p.queue[0].qlen_thresh==40 && p.queue[0].qlen_thresh2==80);
    assert(p.queue[1].qlen_thresh==30 && p.queue[1].qlen_thresh2==60);
    p.queue[0].q.qlen=41;
    assert(rmnet_sch_next_to_drop(&p)==0);
    p.queue[1].q.qlen=61;
    assert(rmnet_sch_next_to_drop(&p)==1);
    p.queue[0].q.qlen=100;
    assert(rmnet_sch_next_to_drop(&p)==0);
    for (int i=0;i<4;i++) rmnet_sch_set_quota(&p,i);
    assert(p.queue[0].pkts_quota==8 && p.queue[0].bytes_quota==262144);
    assert(rmnet_sch_next_to_dequeue(&p)==0);
    p.queue[0].pkts_quota=0;
    assert(rmnet_sch_next_to_dequeue(&p)==1);
    p.queue[1].bytes_quota=0;
    assert(rmnet_sch_next_to_dequeue(&p)==0);
    assert(p.queue[0].pkts_quota==8 && p.queue[1].bytes_quota==131072);
    p.queue[0].q.qlen=p.queue[1].q.qlen=0;
    assert(rmnet_sch_next_to_dequeue(&p)==4);
    puts("PASS: 12 simulated RMNET scheduler checks");
    return 0;
}
