#!/usr/bin/env python3
"""Exercise MPAM dispatch functions with simulated SCMI callbacks."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/mpam/core/mpam.c").read_text()
constants = source[source.index("#define MPAM_ALGO_STR"):source.index("static struct scmi_protocol_handle")]
functions = source[source.index("int qcom_mpam_set_cache_partition("):source.index("static int qcom_mpam_probe(")]
preamble = r"""
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define EXPORT_SYMBOL_GPL(name)
struct scmi_protocol_handle { int unused; };
struct mpam_set_cache_partition { uint32_t value; };
struct mpam_ver_ret { uint32_t value; };
struct mpam_read_cache_portion { uint32_t value; };
struct mpam_config_val { uint32_t value; };
struct mpam_monitor_configuration { uint32_t value; };
struct platform_mpam_bw_ctrl_cfg { uint32_t value; };
struct platform_mpam_read_bw_ctrl { uint32_t value; };
struct platform_mpam_bw_ctrl_config { uint32_t value; };
struct platform_mpam_bw_monitor_cfg { uint32_t value; };
struct qcom_scmi_vendor_ops {
    int (*set_param)(const struct scmi_protocol_handle *, void *, uint64_t, unsigned int, size_t);
    int (*get_param)(const struct scmi_protocol_handle *, void *, uint64_t, unsigned int, size_t, size_t);
};
static struct scmi_protocol_handle *ph;
static const struct qcom_scmi_vendor_ops *ops;
"""
tests = r"""
static unsigned int last_id;
static int response;
static int set_param(const struct scmi_protocol_handle *h, void *buf, uint64_t algo,
                     unsigned int id, size_t size)
{
    if (algo != MPAM_ALGO_STR || !buf || !size || h != ph) return -EINVAL;
    last_id = id;
    return response;
}
static int get_param(const struct scmi_protocol_handle *h, void *buf, uint64_t algo,
                     unsigned int id, size_t tx, size_t rx)
{
    if (algo != MPAM_ALGO_STR || !buf || !rx || h != ph || tx > 32) return -EINVAL;
    last_id = id;
    if (!response) memset(buf, 0x5a, rx);
    return response;
}
#define CHECK(expr) do { if (!(expr)) return 1; ++checks; } while (0)
int main(void)
{
    int checks = 0;
    struct mpam_set_cache_partition a = {0};
    struct mpam_ver_ret v = {0};
    struct mpam_read_cache_portion r = {0};
    struct mpam_config_val c = {0};
    struct mpam_monitor_configuration m = {0};
    struct platform_mpam_bw_ctrl_cfg b = {0};
    struct platform_mpam_read_bw_ctrl br = {0};
    struct platform_mpam_bw_ctrl_config bc = {0};
    struct platform_mpam_bw_monitor_cfg bm = {0};
    const struct qcom_scmi_vendor_ops callbacks = {set_param, get_param};
    CHECK(qcom_mpam_set_cache_partition(&a) == -EPERM);
    CHECK(qcom_mpam_get_version(&v) == -EPERM);
    CHECK(qcom_mpam_get_cache_partition(&r, &c) == -EPERM);
    CHECK(qcom_mpam_config_monitor(&m) == -EPERM);
    CHECK(qcom_mpam_set_platform_bw_ctrl(&b) == -EPERM);
    CHECK(qcom_mpam_get_platform_bw_ctrl(&br, &bc) == -EPERM);
    CHECK(qcom_mpam_set_platform_bw_monitor(&bm) == -EPERM);
    ops = &callbacks;
    response = 17;
    CHECK(qcom_mpam_set_cache_partition(&a) == 17 && last_id == PARAM_SET_CACHE_PARTITION);
    CHECK(qcom_mpam_config_monitor(&m) == 17 && last_id == PARAM_SET_CONFIG_MONITOR);
    CHECK(qcom_mpam_set_platform_bw_ctrl(&b) == 17 && last_id == PARAM_SET_PLATFORM_BW_CTRL);
    CHECK(qcom_mpam_set_platform_bw_monitor(&bm) == 17 && last_id == PARAM_SET_PLATFORM_BW_MONITOR);
    response = 0;
    CHECK(qcom_mpam_get_version(&v) == 0 && last_id == PARAM_GET_MPAM_VERSION && v.value == 0x5a5a5a5a);
    CHECK(qcom_mpam_get_cache_partition(&r, &c) == 0 && last_id == PARAM_GET_CACHE_PARTITION && c.value == 0x5a5a5a5a);
    CHECK(qcom_mpam_get_platform_bw_ctrl(&br, &bc) == 0 && last_id == PARAM_GET_PLATFORM_BW_CTRL_CONFIG && bc.value == 0x5a5a5a5a);
    response = -EIO;
    c.value = 123;
    CHECK(qcom_mpam_get_cache_partition(&r, &c) == -EIO && c.value == 123);
    printf("PASS: %d simulated MPAM dispatch checks\n", checks);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "test.c").write_text(preamble + constants + functions + tests)
    subprocess.run([os.environ.get("CC", "cc"), "-Wall", "-Werror",
                    str(path / "test.c"), "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
