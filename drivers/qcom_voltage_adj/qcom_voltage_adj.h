/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef CODING_BR_QCOM_VOLTAGE_ADJ_H
#define CODING_BR_QCOM_VOLTAGE_ADJ_H

#include <linux/types.h>

int qvadj_get_cur_voltage_overrides(u8 *global_rails_index, u8 *cpu_rails_index);
int qvadj_set_next_voltage_overrides(u8 global_rails_index, u8 cpu_rails_index);

#endif
