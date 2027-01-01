// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

/* TouchComm advances both offsets through the callback ABI. */
struct zte_tpd_report_cursor {
	u32 bit;
	u32 config;
};

struct zte_tpd_touch_report {
	u32 header[2];
	struct syna_touch_object objects[10];
	u32 gesture;
	u16 gesture_data[4];
	u32 field_21c;
	u32 fields_220[13];
};

static_assert(sizeof(struct zte_tpd_report_cursor) == 8);
static_assert(offsetof(struct zte_tpd_touch_report, objects) == 8);
static_assert(offsetof(struct zte_tpd_touch_report, gesture) == 528);
static_assert(offsetof(struct zte_tpd_touch_report, gesture_data) == 532);
static_assert(offsetof(struct zte_tpd_touch_report, field_21c) == 540);
static_assert(offsetof(struct zte_tpd_touch_report, fields_220) == 544);

static __always_inline u32 zte_tpd_report_bits(const u8 *report, u32 bit_length,
					       u32 offset, u32 width)
{
	u32 value = 0, written = 0;

	if (offset + width > bit_length)
		return 0;
	while (written < width) {
		u32 bit = offset & 7;
		u32 count = min(8 - bit, width - written);
		u32 part = (report[offset >> 3] >> bit) & ((1U << count) - 1);

		value |= part << written;
		offset += count;
		written += count;
	}
	return value;
}

/* Preserve the stock callback type check, including the target register in
 * the trap. The parser uses this check before each indirect call.
 */
static __always_inline void zte_tpd_touch_cfi_fail_x9(const void *target)
{
	register unsigned long target_reg asm("x9") = (unsigned long)target;
	register unsigned long type_reg asm("x17") = 1415872911UL;

	asm volatile("brk #0x8229" : : "r"(target_reg), "r"(type_reg) : "memory");
}

static __always_inline void zte_tpd_touch_cfi_fail_x10(const void *target)
{
	register unsigned long target_reg asm("x10") = (unsigned long)target;
	register unsigned long type_reg asm("x17") = 1415872911UL;

	asm volatile("brk #0x822a" : : "r"(target_reg), "r"(type_reg) : "memory");
}

/* Callback checks are performed explicitly using the stock type ID. */
__nocfi int syna_tcm_parse_touch_report(struct tcm_dev *tcm, const u8 *report,
				       unsigned int length, void *touch_data)
{
	struct zte_tpd_touch_report *out = touch_data;
	struct zte_tpd_report_cursor cursor = {};
	const u8 *config;
	u32 config_length, bit_length = 8 * length;
	u32 loop_start, initial_bits, initial_end;
	u32 object = 0, mode = 0, resume = 0, iteration = 0;
	u32 loop_count = 0, value = 0;
	bool count_known = false;

	if (!tcm || !report || !out || !tcm->max_objects)
		return -241;
	if (tcm->touch_config_busy == 1)
		return 0;
	config = tcm->buffer_0190.data;
	config_length = tcm->buffer_0190.data_length;
	if (!config || !config_length) {
		config = default_custom_touch_format;
		config_length = 21;
	}
	memset(out->objects, 0, sizeof(out->objects));
	loop_start = tcm->touch_object_offset;
	initial_bits = tcm->touch_object_bits;
	initial_end = tcm->touch_header_bits + initial_bits;

	for (;;) {
		u32 saved_object = object, saved_mode = mode, saved_resume = resume;
		u32 width, end, field;
		u8 opcode;

 dispatch:
		if (cursor.config >= config_length)
			return cursor.bit;
		opcode = config[cursor.config++];
		resume = cursor.config;
		switch (opcode) {
		case 0:
			return cursor.bit;
		case 1:
		case 2:
			if (initial_end < bit_length) {
				object = 0;
				mode = opcode == 1;
				continue;
			}
			cursor.config = loop_start;
			goto finish;
		case 3:
			if (cursor.bit + initial_bits > bit_length)
				return cursor.bit;
			if (cursor.bit + initial_bits == bit_length) {
				cursor.config = loop_start;
				goto finish;
			}
			resume = saved_resume;
			if (!(saved_mode & 1)) {
				object = saved_object + 1;
				mode = 0;
				if (object < tcm->max_objects)
					cursor.config = saved_resume;
				continue;
			}
			if (!count_known) {
				mode = 1;
				object = saved_object;
				if (cursor.bit < bit_length) {
					object++;
					cursor.config = saved_resume;
				}
				continue;
			}
			iteration++;
			object = saved_object + 1;
			mode = 1;
			if (iteration < loop_count)
				cursor.config = saved_resume;
			continue;
		case 4:
			cursor.bit = (cursor.bit + 7) & ~7U;
			goto finish;
		case 5:
		case 6:
		case 7:
		case 8:
		case 9:
		case 0xA:
		case 0xB:
		case 0xC:
		case 0xD:
		case 0xE:
		case 0xF:
		case 0x11:
		case 0x12:
		case 0x13:
		case 0x14:
		case 0x15:
		case 0x16:
		case 0x17:
		case 0x18:
		case 0x19:
		case 0x1A:
		case 0x1C:
		case 0x1D:
		case 0x1E:
			if (cursor.config >= config_length)
				return -241;
			width = config[cursor.config++];
			if (!width || width > 32)
				return -241;
			value = zte_tpd_report_bits(report, bit_length, cursor.bit, width);
			cursor.bit += width;
			if (opcode == 5) {
				out->field_21c = value;
			} else if (opcode == 6) {
				out->header[0] = value;
				object = value;
				mode = saved_mode;
				resume = saved_resume;
				continue;
			} else if (opcode <= 0xE) {
				u8 *obj = (u8 *)out->objects + sizeof(out->objects[0]) * saved_object;

				if (opcode == 7)
					*obj = value;
				else {
					if (opcode == 0xA)
						field = 20;
					else if (opcode == 0xB || opcode == 0xC)
						field = 4 * (opcode - 8);
					else
						field = 4 * (opcode - 7);
					*(u32 *)(obj + field) = value;
				}
			} else if (opcode == 0x18) {
				out->header[1] = value;
				loop_count = value;
				count_known = true;
				if (!value)
					cursor.config = loop_start;
			} else {
				if (opcode == 0xF)
					field = 0;
				else if (opcode <= 0x17)
					field = 1 + opcode - 0x11;
				else if (opcode <= 0x1A)
					field = 8 + opcode - 0x19;
				else
					field = 10 + opcode - 0x1C;
				out->fields_220[field] = value;
			}
			goto finish;
		case 0x10:
		case 0x1B:
		{
			tcm_custom_touch_callback_fn callback = tcm->custom_gesture_callback;

			if (callback) {
				int status;

				if (*(u32 *)((unsigned long)callback - 4) != 1415872911U)
					zte_tpd_touch_cfi_fail_x10((const void *)callback);
				status = callback(opcode, config, &cursor.config, report,
						  &cursor.bit, length, tcm->custom_gesture_callback_data);
				if (status < 0)
					return status;
				goto finish;
			}
			if (cursor.config >= config_length)
				return -241;
			width = config[cursor.config++];
			end = cursor.bit + width;
			if (opcode == 0x10) {
				if (!width || width > 32) {
					cursor.bit = end;
					out->gesture = value;
					return -241;
				}
				value = zte_tpd_report_bits(report, bit_length, cursor.bit, width);
				out->gesture = value;
			} else if (length >= (end >> 3)) {
				u32 i;

				for (i = 0; i < 4 && 16 * i < width; i++)
					out->gesture_data[i] = zte_tpd_report_bits(report,
						bit_length, cursor.bit + 16 * i, 16);
			}
			cursor.bit = end;
			goto finish;
		}
		default:
		{
			tcm_custom_touch_callback_fn callback = tcm->custom_touch_callback;

			if (callback) {
				int status;

				if (*(u32 *)((unsigned long)callback - 4) != 1415872911U)
					zte_tpd_touch_cfi_fail_x9((const void *)callback);
				status = callback(opcode, config, &cursor.config, report,
						  &cursor.bit, length, tcm->custom_touch_callback_data);
				if (status >= 0)
					goto dispatch;
			}
			if (cursor.config >= config_length)
				return -241;
			cursor.bit += config[cursor.config++];
			goto finish;
		}
		}
 finish:
		resume = saved_resume;
		object = saved_object;
		mode = saved_mode;
	}
}
