#!/usr/bin/env python3
"""Test the compiled driver's counter access and request validation with host shims."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/cpuss_telemetry/cpuss_telemetry.c").read_text()
def extract(pattern):
    match = re.search(pattern, source, re.M | re.S)
    if not match:
        raise ValueError(pattern)
    return match.group(0)

# Each function is extracted independently.
functions = [extract(r"^(?:static )?(?:const char \*|int64_t |int )" + name + r"\(.*?^\}")
             for name in ("get_telemetry_counter_name", "get_telemetry_counter_value", "generic_get", "set_req_update")]
prefix = r"""
#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint32_t u32;
typedef uint64_t u64;
typedef int64_t int64_t;
#define pr_err(...) ((void)0)
#define SCMI_TELEMETRY_ALGO_STR 0x454C454D45545259ULL
#define SET_PARAM_REQUEST_UPDATE 1
struct scmi_protocol_handle { int dummy; };
struct telemetry_global_param_t { u64 match_sequence; };
struct telemetry_counter_attributes_name_t { const char name[16]; };
struct telemetry_counter_attributes_value_t { int64_t value; };
struct qcom_scmi_vendor_ops {
    int (*set_param)(const struct scmi_protocol_handle *, void *, u64, u32, size_t);
};
struct scmi_protocol_handle handle, *ph_telemetry = &handle;
struct telemetry_global_param_t global = {2}, *telemetry = &global;
const struct telemetry_counter_attributes_name_t names[] = {{"one"}, {"two"}}, *pname = names;
struct telemetry_counter_attributes_value_t values[] = {{-4}, {1234}}, *pvalue = values;
static int calls;
static int mock_set(const struct scmi_protocol_handle *h, void *buf, u64 algo, u32 id, size_t size)
{
    assert(h == ph_telemetry && algo == SCMI_TELEMETRY_ALGO_STR);
    assert(id == SET_PARAM_REQUEST_UPDATE && size == sizeof(u64));
    assert(*(u64 *)buf == 9);
    calls++;
    return -EIO;
}
static const struct qcom_scmi_vendor_ops ops = { mock_set }, *vendor_ops = &ops;
"""
suffix = r"""
int main(void)
{
    u32 index = 1;
    u64 value = 0;
    assert(!strcmp(get_telemetry_counter_name(0), "one"));
    assert(!strcmp(get_telemetry_counter_name(1), "two"));
    assert(get_telemetry_counter_value(0) == -4);
    assert(get_telemetry_counter_value(1) == 1234);
    assert(generic_get(&index, &value) == 0 && value == 1234);
    assert(set_req_update(NULL, 0) == -EINVAL && calls == 0);
    assert(set_req_update(NULL, 9) == -EIO && calls == 1);
    puts("PASS: 7 simulated CPUSS telemetry checks");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, *functions, suffix]))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
