#include <assert.h>
#include <netinet/in.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint32_t __be32;
struct rmnet_wlan_fragment_info {
    union { __be32 v4_saddr; struct in6_addr v6_saddr; };
    union { __be32 v4_daddr; struct in6_addr v6_daddr; };
    __be32 id;
    uint16_t ip_len, offset;
    uint8_t ip_proto;
};
static int ipv6_addr_cmp(const struct in6_addr *a, const struct in6_addr *b) {
    return memcmp(a, b, sizeof(*a));
}
#include "functions.inc"
int main(void) {
    struct rmnet_wlan_fragment_info a={.v4_saddr=1,.v4_daddr=2,.id=3,.ip_proto=4}, b=a;
    assert(rmnet_wlan_fragment_match(&a,&b));
    b.id++; assert(!rmnet_wlan_fragment_match(&a,&b)); b=a;
    b.ip_proto=6; assert(!rmnet_wlan_fragment_match(&a,&b)); b=a;
    b.v4_saddr++; assert(!rmnet_wlan_fragment_match(&a,&b)); b=a;
    b.v4_daddr++; assert(!rmnet_wlan_fragment_match(&a,&b));
    memset(&a,0,sizeof(a)); a.ip_proto=6; a.v6_saddr.s6_addr[15]=1; a.v6_daddr.s6_addr[15]=2; b=a;
    assert(rmnet_wlan_fragment_match(&a,&b));
    b.v6_saddr.s6_addr[15]++; assert(!rmnet_wlan_fragment_match(&a,&b)); b=a;
    b.v6_daddr.s6_addr[15]++; assert(!rmnet_wlan_fragment_match(&a,&b));
    puts("PASS: 8 simulated RMNET fragment matching checks");
    return 0;
}
