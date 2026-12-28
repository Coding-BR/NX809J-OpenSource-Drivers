#!/usr/bin/env python3
"""Exercise source-extracted IPCLITE test message packing and host selection."""
from pathlib import Path
import re
import subprocess
import tempfile
from test_phy_qcom_eusb2_repeater import extract_function

ROOT = Path(__file__).resolve().parents[1]
DRIVER = ROOT / "drivers/ipclite-test/test"
source = (DRIVER / "ipclite_test.c").read_text()
header = (DRIVER / "ipclite_test.h").read_text()
params = re.search(r"struct ipclite_test_params \{.*?\n\};", header, re.S).group()
definitions = "\n".join(re.search(r"^#define\s+" + name + r"\s+[^\n]+", header, re.M).group()
                        for name in ("IPCLITE_TEST_HEADER",))
names = ("init_test_params", "get_test_macro", "get_param_macro", "is_enabled_core",
         "is_selected_receiver", "is_selected_sender")
preamble = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#define GENMASK_ULL(h,l) ((UINT64_MAX >> (63-(h))) & (UINT64_MAX << (l)))
#define BIT(n) (1UL << (n))
enum { TEST_CASE=1, PARAM=2, IPCMEM_INVALID_HOST=255 };
"""
tests = r"""
static int checks;
#define CHECK(x) do { assert(x); checks++; } while (0)
int main(void) {
    init_test_params();
    CHECK(test_params.wait==1 && test_params.num_pings==1000 && test_params.num_itr==1);
    CHECK(test_params.selected_senders==1 && test_params.selected_receivers==1);
    CHECK(test_params.num_thread==1 && test_params.num_senders==1 && test_params.num_receivers==1);
    CHECK(test_params.skip_hostid==255 && test_params.selected_test_case==0);
    CHECK(get_test_macro(0,0,0,0,0)==UINT64_C(0xaa01000000000000));
    CHECK(get_test_macro(0x123,0x12,0x1fffff,0x345,0x456)==UINT64_C(0xaa01232fffff4556));
    CHECK(get_param_macro()==(UINT64_C(1)<<56 | UINT64_C(2)<<48 |
          UINT64_C(1000)<<28 | UINT64_C(1)<<16 | UINT64_C(1)<<4 | 1));
    test_params.wait=0x1ff; test_params.num_pings=0x1fffff; test_params.num_itr=0x1fff;
    test_params.selected_receivers=0x1fff; test_params.num_thread=0x1f;
    CHECK(get_param_macro()==UINT64_C(0xff02ffffffffffff));
    test_params.enabled_cores=0x101; test_params.selected_senders=0x10;
    test_params.selected_receivers=0x82;
    CHECK(is_enabled_core(0) && is_enabled_core(8) && !is_enabled_core(1));
    CHECK(is_selected_sender(4) && !is_selected_sender(3));
    CHECK(is_selected_receiver(1) && is_selected_receiver(7) && !is_selected_receiver(0));
    printf("PASS: %d simulated IPCLITE message and host selection checks\n", checks);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    content = (preamble + definitions + "\n" + params +
               "\nstatic struct ipclite_test_params test_params;\n" +
               "\n".join(extract_function(source, name) for name in names) + tests)
    (path / "test.c").write_text(content)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                    "-fsanitize=undefined", "-fno-sanitize-recover=all",
                    str(path / "test.c"), "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
