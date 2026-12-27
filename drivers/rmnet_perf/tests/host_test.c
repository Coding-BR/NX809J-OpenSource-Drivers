#include <arpa/inet.h>
#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include <netinet/udp.h>
#define RMNET_INGRESS_QUIC_PORT 443
#define be16_to_cpu ntohs
#include "functions.inc"
int main(void) {
    const unsigned short ports[][2] = {{443,0}, {0,443}, {443,443}, {80,443}, {80,80}, {0,0}};
    const bool expected[] = {1,1,1,1,0,0};
    for (unsigned int i=0; i<6; ++i) {
        struct udphdr h = {.source=htons(ports[i][0]), .dest=htons(ports[i][1])};
        assert(rmnet_perf_is_quic_packet(&h) == expected[i]);
    }
    puts("PASS: 6 simulated RMNET QUIC port checks");
    return 0;
}
