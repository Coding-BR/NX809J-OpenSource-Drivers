// SPDX-License-Identifier: GPL-2.0-only
#include "zte_tpd_gesture_read.h"

ZTP_DEFINE_FORMATTED_READ(suspend_show, slot_suspend_read, suspend_value, "tp suspend is: %u\n", 30)
