#!/usr/bin/env python3
"""Check the reconstructed SMMU proxy wire structures and queue label on the host."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1] / "drivers/smmu_proxy_dlkm"
message = (root / "smmu-proxy/qti-smmu-proxy-msgq.h").read_text()
gh = (root / "include/linux/gunyah/gh_rm_drv.h").read_text()
labels = (root / "include/linux/gunyah/gh_msgq.h").read_text()

def declaration(text, kind, name):
    pattern = r"^" + kind + r" " + name + r"\s*\{.*?\}(?:\s+__packed)?;"
    match = re.search(pattern, text, re.MULTILINE | re.DOTALL)
    if not match:
        raise ValueError(name)
    return match.group()

parts = ["""
#include <stdint.h>
#include <stddef.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef uint64_t u64;
typedef int32_t s32;
#define __packed __attribute__((packed))
"""]
parts += [declaration(gh, "struct", name) for name in ("gh_acl_entry", "gh_acl_desc")]
parts += [declaration(labels, "enum", "gh_msgq_label"), declaration(message, "enum", "smmu_proxy_msg_type")]
parts += [declaration(message, "struct", name) for name in (
    "smmu_proxy_msg_hdr", "smmu_proxy_resp_hdr", "smmu_proxy_map_req", "smmu_proxy_map_resp",
    "smmu_proxy_unmap_req", "smmu_proxy_unmap_resp", "smmu_proxy_switch_sid_req", "smmu_proxy_switch_sid_resp")]
parts.append(r"""
int main(void) {
 struct smmu_proxy_switch_sid_req req = {{SMMU_PROXY_SWITCH_SID, sizeof(req)}, 7, 1};
 unsigned char expected[16] = {5,0,0,0,16,0,0,0,7,0,0,0,1,0,0,0};
 assert(GH_MSGQ_LABEL_SMMU_PROXY == 0x10a);
 assert(SMMU_PROXY_MAP == 0 && SMMU_PROXY_SWITCH_SID == 5);
 assert(sizeof(struct gh_acl_entry) == 4);
 assert(sizeof(struct smmu_proxy_msg_hdr) == 8);
 assert(sizeof(struct smmu_proxy_resp_hdr) == 12);
 assert(offsetof(struct smmu_proxy_map_req, acl_desc.acl_entries[2]) == 28);
 assert(sizeof(struct smmu_proxy_map_resp) == 28);
 assert(sizeof(struct smmu_proxy_unmap_req) == 12);
 assert(sizeof(struct smmu_proxy_switch_sid_req) == 16);
 assert(memcmp(&req, expected, sizeof(req)) == 0);
 puts("PASS: 10 simulated SMMU proxy message checks");
 return 0;
}
""")
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "test.c").write_text("\n".join(parts))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(path / "test.c"),
                    "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
