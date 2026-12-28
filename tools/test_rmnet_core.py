#!/usr/bin/env python3
"""Exercise original RMNET packet classification helpers with host fixtures."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/rmnet_core/rmnet_map_data.c").read_text()
header = (root / "drivers/rmnet_core/rmnet_map.h").read_text()
def extract(text, pattern):
    match = re.search(pattern, text, re.M | re.S)
    if not match:
        raise ValueError(pattern)
    return match.group()

definitions = [
    extract(header, r"^enum rmnet_map_v5_close_type \{.*?^\};"),
    extract(header, r"^enum rmnet_map_v5_close_value \{.*?^\};"),
    extract(header, r"^struct rmnet_map_v5_nl_pair \{.*?^\} __aligned\(1\);"),
    "#define RMNET_MAP_V5_MAX_NLOS 6",
    extract(header, r"^struct rmnet_map_v5_coal_header \{.*?^\} __aligned\(1\);"),
    extract(source, r"^bool rmnet_map_v5_csum_buggy\(.*?^\}"),
    extract(source, r"^int rmnet_map_tx_agg_skip\(.*?^\}"),
]
prefix = r"""
#include <assert.h>
#include <arpa/inet.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t u8;
typedef uint16_t __be16;
#define __aligned(x)
#define ETH_P_IP 0x0800
#define ETH_P_IPV6 0x86dd
#define NEXTHDR_FRAGMENT 44
struct iphdr { u8 pad[9], protocol; };
struct ipv6hdr { u8 pad[6], nexthdr, rest[33]; };
struct frag_hdr { u8 nexthdr; };
struct sk_buff { u8 *data; uint16_t protocol; };
"""
suffix = r"""
int main(void) {
    struct rmnet_map_v5_coal_header h = {0};
    h.num_nlos = 1; h.nl_pairs[0].num_packets = 1;
    h.close_type = RMNET_MAP_COAL_CLOSE_COAL;
    assert(rmnet_map_v5_csum_buggy(&h));
    h.num_nlos = 2; assert(!rmnet_map_v5_csum_buggy(&h));
    h.num_nlos = 1; h.nl_pairs[0].num_packets = 2;
    assert(!rmnet_map_v5_csum_buggy(&h));
    h.nl_pairs[0].num_packets = 1; h.close_type = RMNET_MAP_COAL_CLOSE_HW;
    h.close_value = RMNET_MAP_COAL_CLOSE_HW_PKT; assert(rmnet_map_v5_csum_buggy(&h));
    h.close_value = RMNET_MAP_COAL_CLOSE_HW_BYTE; assert(rmnet_map_v5_csum_buggy(&h));
    h.close_value = RMNET_MAP_COAL_CLOSE_HW_TIME; assert(rmnet_map_v5_csum_buggy(&h));
    h.close_value = RMNET_MAP_COAL_CLOSE_HW_EVICT; assert(!rmnet_map_v5_csum_buggy(&h));
    u8 data[64] = {0}; struct sk_buff skb = {data, htons(ETH_P_IP)};
    data[9] = IPPROTO_ICMP; assert(rmnet_map_tx_agg_skip(&skb, 0));
    data[9] = 6; assert(!rmnet_map_tx_agg_skip(&skb, 0));
    skb.protocol = htons(ETH_P_IPV6); data[6] = IPPROTO_ICMPV6;
    assert(rmnet_map_tx_agg_skip(&skb, 0));
    data[6] = NEXTHDR_FRAGMENT; data[40] = IPPROTO_ICMPV6;
    assert(rmnet_map_tx_agg_skip(&skb, 0));
    data[40] = 6; assert(!rmnet_map_tx_agg_skip(&skb, 0));
    puts("PASS: 12 simulated RMNET packet classification checks"); return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, *definitions, suffix]))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
