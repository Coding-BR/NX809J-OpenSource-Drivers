#include <assert.h>
#include <arpa/inet.h>
#include <netinet/tcp.h>
#include <stdint.h>
#include <stdio.h>
typedef uint32_t u32;
#define cpu_to_be16(x) htons(x)
#define TCP_MAX_WSCALE 14
#define TCPOPT_EOL 0
#define TCPOPT_NOP 1
#define TCPOPT_WINDOW 3
static unsigned configure_knob1, knob1, configure_knob2, knob2;
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wsign-compare"
#include "functions.inc"
#pragma GCC diagnostic pop
int main(void) {
    struct { struct tcphdr tcp; unsigned char opts[8]; } p={0};
    p.tcp.doff=6; p.opts[0]=TCPOPT_WINDOW; p.opts[1]=3; p.opts[2]=2;
    configure_knob1=configure_knob2=1; knob1=70000; knob2=20;
    p.tcp.syn=1;
    rmnet_perf_mangle_syn_ack(&p.tcp);
    assert(knob1==70000 && p.tcp.window==0 && p.opts[2]==2);
    p.tcp.ack=1;
    rmnet_perf_mangle_syn_ack(&p.tcp);
    assert(knob1==65535 && ntohs(p.tcp.window)==65535);
    assert(knob2==14 && p.opts[2]==14);
    p.opts[1]=1; p.opts[2]=4;
    rmnet_perf_mangle_syn_ack(&p.tcp);
    assert(p.opts[2]==4);
    p.opts[0]=TCPOPT_NOP; p.opts[1]=TCPOPT_EOL;
    rmnet_perf_mangle_syn_ack(&p.tcp);
    assert(p.opts[2]==4);
    p.opts[0]=TCPOPT_WINDOW; p.opts[1]=9;
    rmnet_perf_mangle_syn_ack(&p.tcp);
    assert(p.opts[2]==4);
    puts("PASS: 6 simulated RMNET TCP option checks");
    return 0;
}
