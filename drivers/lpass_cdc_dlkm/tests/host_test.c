#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
struct device { struct device *parent; const char *of_node; };
static bool of_device_is_compatible(const char *node, const char *compatible)
{ return node && strcmp(node, compatible) == 0; }
#include "functions.inc"
int main(void)
{
    struct device codec = {NULL, "qcom,lpass-cdc"};
    struct device child = {&codec, "qcom,other"};
    struct device other = {NULL, "qcom,other"};
    struct device other_child = {&other, NULL};
    assert(lpass_cdc_is_valid_codec_dev(&codec));
    assert(!lpass_cdc_is_valid_codec_dev(&child));
    assert(lpass_cdc_is_valid_child_dev(&child));
    assert(!lpass_cdc_is_valid_child_dev(&other_child));
    assert(!lpass_cdc_is_valid_codec_dev(&other));
    puts("PASS: 5 simulated LPASS device matching checks");
}
