/* SPDX-License-Identifier: GPL-2.0-only */
#define main zte_ir_host_test_main
#include "host_test.c"
#undef main

/* Host-only bridge for comparison with the original ARM64 write routine. */
int zte_ir_host_encode(const u32 *pulses, size_t count, u32 speed,
                      u16 *output, size_t *words)
{
	struct zte_ir_runtime *runtime = calloc(1, sizeof(*runtime));
	int result;

	if (!runtime)
		return -ENOMEM;
	runtime->stock.pattern_high = 0x001f;
	reset_fake();
	mutex_lock(&runtime->stock.buf_lock);
	result = zte_ir_encode_pulses(runtime, pulses, count, speed, words);
	mutex_unlock(&runtime->stock.buf_lock);
	if (!result)
		memcpy(output, runtime->stock.tx_buf, *words * sizeof(*output));
	free(runtime);
	return result;
}
