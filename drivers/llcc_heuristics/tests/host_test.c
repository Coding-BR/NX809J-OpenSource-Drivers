#include <stdint.h>
#include <stddef.h>
#include <assert.h>
#include <stdio.h>
typedef uint32_t u32;
#define __packed __attribute__((packed))
#include "../include/soc/qcom/llcc_heuristics.h"
struct scmi_protocol_handle { int id; };
struct qcom_scmi_vendor_ops { int (*set_param)(const struct scmi_protocol_handle *, void *, uint64_t, u32, size_t); };
static struct scmi_protocol_handle handle;
static struct scmi_protocol_handle *ph = &handle;
static void *expected;
static size_t expected_size;
static u32 expected_id;
static int fake_set(const struct scmi_protocol_handle *h, void *buf, uint64_t algo, u32 id, size_t size)
{ assert(h == ph && buf == expected && algo == SCID_HEURISTICS_SCMI_STR && id == expected_id && size == expected_size); return -7; }
static const struct qcom_scmi_vendor_ops operations = {fake_set}, *ops = &operations;
#include "functions.inc"
int main(void) {
    struct scid_heuristics_params a = {0};
    struct scid_heuristics_params_v2 b = {0};
    expected=&a; expected_size=sizeof(a); expected_id=HEURISTICS_INIT;
    assert(qcom_llcc_set_params(&a,expected_id) == -7);
    expected=&b; expected_size=sizeof(b); expected_id=SCID_ACTIVATION_CONTROL;
    assert(qcom_llcc_set_params_v2(&b,expected_id) == -7);
    puts("PASS: 2 simulated LLCC SCMI dispatch checks");
}
