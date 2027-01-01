/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef _SYNA_TCM_TESTING_FRAME_IMPL_H
#define _SYNA_TCM_TESTING_FRAME_IMPL_H

/* The stock code uses 32-bit byte offsets and reuses the first limit
 * when the supplied limit buffer is shorter than the frame.
 */
static __always_inline bool syna_testing_frame_impl(u8 *data, size_t size,
		u32 rows, int columns, syna_testing_frame_check_fn check,
		const void *limit, size_t limit_size)
{
	u32 row, column, offset = 0;
	u32 expected = 2U * rows * (u32)columns;
	bool result = true;

	if (!check || !data || !limit) {
		printk("\0013[error] %s: Invalid parameters to check frame data\n",
		       "syna_tcm_testing_check_frame_data");
		return false;
	}
	if (expected > size) {
		printk("\0013[error] %s: Data size mismatched, input:%d (expected:%d)\n",
		       "syna_tcm_testing_check_frame_data", (u32)size, expected);
		return false;
	}
	if ((s32)rows < 1)
		return true;

	for (row = 0; row < rows; row++) {
		for (column = 0; (s32)column < columns; column++) {
			s32 delta = (s32)(offset + 2U * column);
			void *sample = data + delta;
			void *threshold = (u8 *)limit + (limit_size >= size ? delta : 0);

			result &= check(sample, threshold, column, row);
		}
		offset += 2U * (u32)columns;
	}
	return result;
}
#endif
