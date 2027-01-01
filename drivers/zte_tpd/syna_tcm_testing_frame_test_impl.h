/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef _SYNA_TCM_TESTING_FRAME_TEST_IMPL_H
#define _SYNA_TCM_TESTING_FRAME_TEST_IMPL_H

extern int syna_tcm_buf_copy(struct tcm_buffer *dst, struct tcm_buffer *src);

static __always_inline int syna_testing_frame_test(struct tcm_dev *tcm,
		struct testing_item *item, bool dual_firmware, bool raw)
{
	struct tcm_buffer buffer = {};
	struct testing_limit *limit;
	struct device *dev;
	const char *name = raw ? "syna_tcm_testing_full_raw" : "syna_tcm_testing_noise";
	const char *result_name = "fail";
	syna_testing_frame_check_fn upper = raw ? syna_tcm_testing_0500_check_upper_bound :
						 syna_tcm_testing_0A00_check_upper_bound;
	syna_testing_frame_check_fn lower = raw ? syna_tcm_testing_0500_check_lower_bound :
						 syna_tcm_testing_0A00_check_lower_bound;
	bool upper_ok = false, lower_ok = false;
	int result;

	if (!tcm || !item)
		return -161;
	_mutex_init(buffer.mutex, "(struct mutex *)ptr", raw ?
		    &syna_pal_mutex_alloc___key_6 : &syna_pal_mutex_alloc___key_4);
	result = syna_tcm_run_production_test(tcm, raw ? 5 : 10, &buffer, 0);
	if (result < 0) {
		printk("\0013[error] %s: Fail to run test PID%d\n", name, raw ? 5 : 10);
		item->result = false;
		result = -163;
	} else {
		if (item->result_data) {
			if (raw)
				syna_tcm_buf_copy_1(item->result_data, &buffer);
			else
				syna_tcm_buf_copy(item->result_data, &buffer);
		}
		if (dual_firmware) {
			item->result = true;
		} else {
			limit = item->limit_primary;
			if (limit) {
				if (raw)
					upper_ok = syna_tcm_testing_check_frame_data_0(
						buffer.data, buffer.data_length,
						tcm->num_of_image_rows, tcm->num_of_image_cols,
						upper, limit->data, limit->size);
				else
					upper_ok = syna_tcm_testing_check_frame_data(
						buffer.data, buffer.data_length,
						tcm->num_of_image_rows, tcm->num_of_image_cols,
						upper, limit->data, limit->size);
			}
			limit = item->limit_secondary;
			if (limit) {
				if (raw)
					lower_ok = syna_tcm_testing_check_frame_data_0(
						buffer.data, buffer.data_length,
						tcm->num_of_image_rows, tcm->num_of_image_cols,
						lower, limit->data, limit->size);
				else
					lower_ok = syna_tcm_testing_check_frame_data(
						buffer.data, buffer.data_length,
						tcm->num_of_image_rows, tcm->num_of_image_cols,
						lower, limit->data, limit->size);
			}
			item->result = upper_ok && lower_ok;
			if (!item->result)
				result = -162;
		}
		if (item->result)
			result_name = "pass";
	}
	printk("\0016[info ] %s: Result = %s\n", name, result_name);
	if (buffer.lock_depth)
		printk("\0013[error] %s: Buffer still in used, %d references\n",
		       "syna_tcm_buf_release", buffer.lock_depth);
	dev = syna_request_managed_device();
	if (dev) {
		if (buffer.data)
			devm_kfree(dev, buffer.data);
	} else {
		printk("\0013[error] %s: Invalid managed device\n", "syna_pal_mem_free");
	}
	return result;
}
#endif
