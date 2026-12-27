// SPDX-License-Identifier: GPL-2.0-only
#include <linux/regulator/consumer.h>
#include "defs.h"

static int syna_set_rail(u32 control, struct regulator *reg, int gpio,
			 int value, bool enable)
{
	if (!control)
		return 0;
	if (control == 1) {
		if (IS_ERR_OR_NULL(reg))
			return -ENODEV;
		return enable ? regulator_enable(reg) : regulator_disable(reg);
	}
	if (gpio_is_valid(gpio) && gpio > 0)
		gpiod_set_raw_value(gpio_to_desc(gpio), value);
	return 0;
}

int syna_spi_power_on(struct syna_hw_interface *hw, bool on)
{
	int ret;

	if (!hw)
		return -EINVAL;
	if (on) {
		ret = syna_set_rail(hw->avdd_control, hw->avdd_reg, hw->avdd_gpio,
				    hw->power_on_state, true);
		if (ret)
			return ret;
		if (hw->avdd_control && hw->avdd_on_delay_ms)
			msleep(hw->avdd_on_delay_ms);
		ret = syna_set_rail(hw->vdd_control, hw->vdd_reg, hw->vdd_gpio,
				    hw->power_on_state, true);
		if (ret)
			return ret;
		if (hw->vdd_control && hw->vdd_on_delay_ms)
			msleep(hw->vdd_on_delay_ms);
		return 0;
	}

	ret = syna_set_rail(hw->vdd_control, hw->vdd_reg, hw->vdd_gpio,
			    !hw->power_on_state, false);
	if (ret)
		return ret;
	if (hw->vdd_control && hw->vdd_off_delay_ms)
		msleep(hw->vdd_off_delay_ms);
	ret = syna_set_rail(hw->avdd_control, hw->avdd_reg, hw->avdd_gpio,
			    !hw->power_on_state, false);
	if (ret)
		return ret;
	if (hw->avdd_control && hw->avdd_off_delay_ms)
		msleep(hw->avdd_off_delay_ms);
	if (gpio_is_valid(hw->reset_gpio) && hw->reset_gpio > 0) {
		gpiod_direction_output_raw(gpio_to_desc(hw->reset_gpio), 0);
		usleep_range(10000, 11000);
	}
	return 0;
}
