/* SPDX-License-Identifier: GPL-2.0-only */
#include <assert.h>
#include <errno.h>
#include <stdio.h>
#include <stdint.h>
#include <limits.h>
#define EXT_DISPLAY_TYPE_MAX UINT32_MAX
#define MSM_EXT_DISP_MAX_CODECS 2
#define pr_err(...) ((void)0)
struct platform_device { int unused; };
struct msm_ext_disp_codec_id { uint32_t type; int ctrl_id, stream_id; };
typedef void (*operation)(void);
struct msm_ext_disp_audio_codec_ops {
    operation audio_info_setup, get_audio_edid_blk, cable_status, get_intf_id;
    operation teardown_done, acknowledge, ready;
};
struct msm_ext_disp_init_data {
    struct msm_ext_disp_codec_id codec;
    struct msm_ext_disp_audio_codec_ops codec_ops;
    struct platform_device *pdev;
};
#include "function.inc"
static void callback(void) {}
int main(void) {
    struct platform_device dev = {0};
    struct msm_ext_disp_init_data data = {
        .codec = {1, 0, 0}, .codec_ops = {callback, callback, callback, callback, callback, callback, callback},
        .pdev = &dev
    };
    assert(msm_ext_disp_validate_intf(NULL) == -EINVAL);
    assert(msm_ext_disp_validate_intf(&data) == 0);
    data.pdev = NULL; assert(msm_ext_disp_validate_intf(&data) == -EINVAL); data.pdev = &dev;
    data.codec.type = EXT_DISPLAY_TYPE_MAX; assert(msm_ext_disp_validate_intf(&data) == -EINVAL); data.codec.type = 1;
    data.codec.ctrl_id = 2; assert(msm_ext_disp_validate_intf(&data) == -EINVAL); data.codec.ctrl_id = 1;
    data.codec.stream_id = 2; assert(msm_ext_disp_validate_intf(&data) == -EINVAL); data.codec.stream_id = 1;
    assert(msm_ext_disp_validate_intf(&data) == 0);
    data.codec_ops.audio_info_setup = NULL; assert(msm_ext_disp_validate_intf(&data) == -EINVAL); data.codec_ops.audio_info_setup = callback;
    data.codec_ops.get_audio_edid_blk = NULL; assert(msm_ext_disp_validate_intf(&data) == -EINVAL); data.codec_ops.get_audio_edid_blk = callback;
    data.codec_ops.cable_status = NULL; assert(msm_ext_disp_validate_intf(&data) == -EINVAL); data.codec_ops.cable_status = callback;
    data.codec_ops.get_intf_id = NULL; assert(msm_ext_disp_validate_intf(&data) == -EINVAL); data.codec_ops.get_intf_id = callback;
    data.codec_ops.teardown_done = NULL; assert(msm_ext_disp_validate_intf(&data) == -EINVAL); data.codec_ops.teardown_done = callback;
    data.codec_ops.acknowledge = NULL; assert(msm_ext_disp_validate_intf(&data) == -EINVAL); data.codec_ops.acknowledge = callback;
    data.codec_ops.ready = NULL; assert(msm_ext_disp_validate_intf(&data) == -EINVAL);
    puts("PASS: 12 simulated external display validation checks");
    return 0;
}
