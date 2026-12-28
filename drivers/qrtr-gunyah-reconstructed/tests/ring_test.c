// SPDX-License-Identifier: GPL-2.0-only
// Host-only test for the extracted FIFO functions.
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stddef.h>
typedef uint32_t u32;
typedef uint32_t __le32;
struct gunyah_pipe {
    __le32 *tail, *head, *read_notify;
    void *fifo;
    size_t length;
};
#define le32_to_cpu(x) (x)
#define cpu_to_le32(x) (x)
#define WARN_ON_ONCE(x) (x)
#define min_t(type, a, b) ((type)(a) < (type)(b) ? (type)(a) : (type)(b))
#define memcpy_fromio memcpy
#define memcpy_toio memcpy
#define smp_wmb() do { } while (0)
#define FIFO_FULL_RESERVE 8
#include "ring_impl.h"

int main(void)
{
    unsigned char fifo[64], output[64], input[64];
    u32 head, tail;
    struct gunyah_pipe pipe = { .head = &head, .tail = &tail,
                                .fifo = fifo, .length = sizeof(fifo) };
    unsigned long checks = 0;
    for (unsigned i = 0; i < 64; i++)
        input[i] = (unsigned char)(i + 1);
    for (head = 0; head < 64; head++) {
        for (tail = 0; tail < 64; tail++) {
            size_t used = (head + 64 - tail) % 64;
            size_t free = 64 - used;
            size_t available = free < 8 ? 0 : free - 8;
            if (gunyah_rx_avail(&pipe) != used ||
                gunyah_tx_avail(&pipe) != available)
                return 1;
            checks += 2;
        }
    }
    for (tail = 0; tail < 64; tail++) {
        for (unsigned offset = 0; offset < 64; offset++) {
            for (unsigned count = 0; count <= 64; count++) {
                for (unsigned i = 0; i < 64; i++) fifo[i] = input[i];
                memset(output, 0, sizeof(output));
                gunyah_rx_peak(&pipe, output, offset, count);
                for (unsigned i = 0; i < count; i++)
                    if (output[i] != input[(tail + offset + i) % 64])
                        return 2;
                checks++;
                u32 saved = tail;
                gunyah_rx_advance(&pipe, count);
                if (tail != (saved + count) % 64) return 3;
                tail = saved;
                checks++;
            }
        }
    }
    for (head = 0; head < 64; head++) {
        for (unsigned count = 0; count <= 56; count++) {
            u32 saved = head;
            memset(fifo, 0, sizeof(fifo));
            gunyah_tx_write(&pipe, input, count);
            if (head != (saved + count) % 64) return 4;
            for (unsigned i = 0; i < count; i++)
                if (fifo[(saved + i) % 64] != input[i]) return 5;
            head = saved;
            checks++;
        }
    }
    printf("PASS: %lu simulated QRTR Gunyah FIFO checks\n", checks);
    return 0;
}
