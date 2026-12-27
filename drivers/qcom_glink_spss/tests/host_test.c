#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint32_t u32;
typedef uint32_t __le32;
#define le32_to_cpu(x) (x)
#define cpu_to_le32(x) (x)
#define min_t(t, x, y) ((t)(x) < (t)(y) ? (t)(x) : (t)(y))
#define FIFO_FULL_RESERVE 8
#define TX_BLOCKED_CMD_RESERVE 8
struct qcom_glink_pipe { size_t length; };
struct glink_spss_pipe {
    struct qcom_glink_pipe native;
    __le32 *tail, *head;
    void *fifo;
};
#define to_spss_pipe(p) ((struct glink_spss_pipe *)(p))
#include "functions.inc"
int main(void)
{
    __le32 head = 4, tail = 28;
    char fifo[32] = {0};
    struct glink_spss_pipe p = {{32}, &tail, &head, fifo};
    assert(glink_spss_rx_avail(&p.native) == 8);
    head = 30; tail = 20;
    assert(glink_spss_rx_avail(&p.native) == 10);
    glink_spss_rx_advance(&p.native, 15);
    assert(tail == 3);
    head = 4; tail = 28;
    assert(glink_spss_tx_avail(&p.native) == 8);
    head = 28; tail = 4;
    assert(glink_spss_tx_avail(&p.native) == 0);
    head = tail = 0;
    assert(glink_spss_tx_avail(&p.native) == 16);
    assert(glink_spss_tx_write_one(&p, 30, "abcd", 4) == 2);
    assert(fifo[30] == 'a' && fifo[31] == 'b');
    assert(fifo[0] == 'c' && fifo[1] == 'd');
    assert(glink_spss_tx_write_one(&p, 2, "ef", 2) == 4 && fifo[2] == 'e');
    puts("PASS: 10 simulated GLINK SPSS FIFO checks");
}
