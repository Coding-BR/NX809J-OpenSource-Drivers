#!/usr/bin/env python3
"""Run selected actual memshare functions with host-only kernel stubs."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
driver = root / "drivers/msm_memshare"
source = (driver / "msm_memshare.c").read_text()


def function(name):
    match = re.search(r"(?m)^(?:static (?:inline )?)?(?:bool|int|void) " + name + r"\(", source)
    if not match:
        raise ValueError("Missing function " + name)
    start = match.start()
    opening = source.index("{", match.end())
    depth = 1
    pos = opening + 1
    while depth:
        if pos >= len(source):
            raise ValueError("Unclosed function " + name)
        depth += (source[pos] == "{") - (source[pos] == "}")
        pos += 1
    return source[start:pos]


preamble = r"""
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <errno.h>
typedef uint32_t u32;
typedef uint64_t phys_addr_t;
struct device { int unused; };
#include "msm_memshare.h"
#include "heap_mem_ext_v01.h"
#define dev_dbg(...) ((void)0)
#define dev_err(...) ((void)0)
#define QMI_RESULT_SUCCESS_V01 0
#define QMI_RESULT_FAILURE_V01 1
#define QMI_ERR_NONE_V01 0
#define QMI_ERR_NO_MEMORY_V01 2
#define GFP_KERNEL 0
static struct mem_blocks memblock[MAX_CLIENTS];
static uint32_t num_clients;
static unsigned long attrs;
static int allocation_fails;
static char storage[16];
static void *dma_alloc_attrs(struct device *dev, unsigned int size, phys_addr_t *addr,
                             int flags, unsigned long attributes)
{
    (void)dev; (void)size; (void)flags; (void)attributes;
    if (allocation_fails) return NULL;
    *addr = 0x12340000;
    return storage;
}
"""
tests = r"""
#define EXPECT(expr) do { if (!(expr)) { fprintf(stderr, "Failed at line %d\n", __LINE__); return 1; } ++checks; } while (0)
int main(void)
{
    int checks = 0, flag = 0;
    struct device dev = {0};
    struct mem_blocks block = {0};
    struct mem_alloc_generic_resp_msg_v01 resp = {0};
    initialize_client();
    num_clients = 2;
    EXPECT(memblock[0].client_id == DHMS_MEM_CLIENT_INVALID);
    EXPECT(memblock[0].sequence_id == (uint32_t)-1);
    EXPECT(!is_shared_mapping(NULL));
    EXPECT(!is_shared_mapping(&block));
    block.hyp_map_info.num_vmids = 2;
    EXPECT(is_shared_mapping(&block));
    EXPECT(check_client(4, 1, FREE) == DHMS_MEM_CLIENT_INVALID);
    EXPECT(check_client(4, 1, CHECK) == 0);
    EXPECT(check_client(4, 1, CHECK) == 0);
    EXPECT(check_client(4, 2, FREE) == DHMS_MEM_CLIENT_INVALID);
    EXPECT(check_client(5, 2, 0) == 1);
    EXPECT(memshare_alloc(&dev, 8, NULL) == -ENOMEM);
    allocation_fails = 1;
    EXPECT(memshare_alloc(&dev, 8, &block) == -ENOMEM);
    allocation_fails = 0;
    EXPECT(memshare_alloc(&dev, 8, &block) == 0 && block.phy_addr == 0x12340000);
    memblock[0].phy_addr = block.phy_addr;
    memblock[0].size = 8;
    memblock[0].sequence_id = 7;
    fill_alloc_response(&resp, 0, &flag);
    EXPECT(resp.resp.result == QMI_RESULT_SUCCESS_V01 && resp.resp.error == QMI_ERR_NONE_V01);
    EXPECT(resp.sequence_id_valid && resp.sequence_id == 7);
    EXPECT(resp.dhms_mem_alloc_addr_info_valid && resp.dhms_mem_alloc_addr_info_len == 1);
    EXPECT(resp.dhms_mem_alloc_addr_info[0].phy_addr == 0x12340000 &&
          resp.dhms_mem_alloc_addr_info[0].num_bytes == 8);
    flag = 1;
    fill_alloc_response(&resp, 0, &flag);
    EXPECT(resp.resp.result == QMI_RESULT_FAILURE_V01 && resp.resp.error == QMI_ERR_NO_MEMORY_V01);
    memblock[0].allotted = memblock[0].guarantee = 1;
    free_client(0);
    EXPECT(!memblock[0].phy_addr && !memblock[0].virtual_addr);
    EXPECT(!memblock[0].allotted && !memblock[0].guarantee);
    EXPECT(memblock[0].sequence_id == (uint32_t)-1 && memblock[0].memory_type == MEMORY_CMA);
    printf("PASS: %d simulated memshare allocation and client checks\n", checks);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    shim = tmp / "linux/soc/qcom/qmi.h"
    shim.parent.mkdir(parents=True)
    shim.write_text("#include <stdint.h>\nstruct qmi_elem_info { int unused; };\n"
                    "struct qmi_response_type_v01 { uint16_t result, error; };\n")
    code = tmp / "test.c"
    code.write_text(preamble + "\n".join(function(n) for n in (
        "is_shared_mapping", "check_client", "free_client", "initialize_client",
        "fill_alloc_response", "memshare_alloc")) + tests)
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-I", str(tmp), "-I",
                    str(driver), str(code), "-o", str(tmp / "test")], check=True)
    subprocess.run([str(tmp / "test")], check=True)
